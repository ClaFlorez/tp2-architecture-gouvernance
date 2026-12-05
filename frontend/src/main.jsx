import { useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { api } from "./api.js";
import "./style.css";

const labels = {
  NEW: "Nouvelle",
  ASSIGNED: "Affectée",
  IN_PROGRESS: "En cours",
  RESOLVED: "Résolue",
  CLOSED: "Fermée",
};
const profiles = {
  laura: "Laura · Employée",
  hugo: "Hugo · Employé",
  marc: "Marc · Agent",
  claudia: "Claudia · Superviseure",
};

function Status({ value }) {
  return (
    <span className="status" data-status={value}>
      {labels[value]}
    </span>
  );
}

function Login({ onLogin, busy }) {
  return (
    <form className="card login" onSubmit={onLogin}>
      <h2>Connexion de démonstration</h2>
      <fieldset disabled={busy}>
        <label>
          Profil
          <select name="profile">
            {Object.entries(profiles).map(([id, name]) => (
              <option key={id} value={id}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Mot de passe
          <input name="password" type="password" autoComplete="off" required />
        </label>
        <p className="hint">
          Mot de passe de démonstration · <code>demo-tp2</code>
        </p>
        <button>Se connecter</button>
      </fieldset>
    </form>
  );
}

function RequestDetails({ item, actor, execute }) {
  const base = `/requests/${item.id}`;
  const supervisor = actor.role === "SUPERVISOR";
  const next = supervisor
    ? { RESOLVED: "CLOSED" }[item.status]
    : { ASSIGNED: "IN_PROGRESS", IN_PROGRESS: "RESOLVED" }[item.status];
  const noteAllowed =
    item.notes && actor.internal_notes && item.status !== "CLOSED";
  const assignAllowed = supervisor && item.status === "NEW";
  return (
    <article className="card detail" aria-label="Détail de la demande">
      <Status value={item.status} />
      <h2>{item.title}</h2>
      <dl>
        <div>
          <dt>Identifiant</dt>
          <dd>{item.id}</dd>
        </div>
        <div>
          <dt>Demandeur</dt>
          <dd>{item.requester_id}</dd>
        </div>
        <div>
          <dt>Agent</dt>
          <dd>{item.assignee_id ?? "À affecter"}</dd>
        </div>
      </dl>
      <p className="description">{item.description}</p>
      {assignAllowed && (
        <button
          type="button"
          onClick={() => execute(`${base}/assign`, { assignee_id: "marc" })}
        >
          Affecter à Marc
        </button>
      )}
      {next && actor.role !== "EMPLOYEE" && (
        <button
          type="button"
          onClick={() => execute(`${base}/status`, { new_status: next })}
        >
          {
            {
              IN_PROGRESS: "Commencer le traitement",
              RESOLVED: "Déclarer résolue",
              CLOSED: "Fermer la demande",
            }[next]
          }
        </button>
      )}
      {item.notes && (
        <section className="notes">
          <h3>Notes internes</h3>
          {item.notes.length ? (
            <ul>
              {item.notes.map((note, index) => (
                <li key={index}>
                  <strong>{note.author_id}</strong> · {note.text}
                </li>
              ))}
            </ul>
          ) : (
            <p className="hint">Aucune note.</p>
          )}
          {noteAllowed && (
            <form
              onSubmit={(event) => {
                event.preventDefault();
                const form = event.currentTarget;
                const text = new FormData(form).get("note");
                execute(`${base}/notes`, { text }, () => form.reset());
              }}
            >
              <label>
                Note interne
                <textarea name="note" maxLength={2000} required />
              </label>
              <button>Ajouter la note</button>
            </form>
          )}
        </section>
      )}
    </article>
  );
}

function App() {
  const [session, setSession] = useState(null);
  const [items, setItems] = useState([]);
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const keys = useRef(new Map());
  const active = useRef(false);

  async function run(action) {
    if (active.current) return;
    active.current = true;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await action();
    } catch (problem) {
      setError(problem.message);
    } finally {
      active.current = false;
      setBusy(false);
    }
  }

  function listPath(status) {
    return status
      ? `/requests?status=${encodeURIComponent(status)}`
      : "/requests";
  }

  function login(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    run(async () => {
      const auth = `Basic ${btoa(`${form.get("profile")}:${form.get("password")}`)}`;
      const actor = await api(auth, "/me");
      setItems(await api(auth, listPath("")));
      setSession({ actor, auth });
    });
  }

  function logout() {
    setSession(null);
    setItems([]);
    setSelected(null);
    setFilter("");
    setError("");
    setNotice("");
    keys.current.clear();
  }

  function showRequest(id) {
    run(async () => {
      setSelected(null);
      setSelected(
        await api(session.auth, `/requests/${encodeURIComponent(id.trim())}`),
      );
    });
  }

  function changeFilter(value) {
    run(async () => {
      setItems(await api(session.auth, listPath(value)));
      setFilter(value);
    });
  }

  function execute(path, body, onSaved) {
    run(async () => {
      const signature = JSON.stringify([path, body]);
      if (!keys.current.has(signature))
        keys.current.set(signature, crypto.randomUUID());
      let result;
      try {
        result = await api(session.auth, path, {
          key: keys.current.get(signature),
          body,
        });
      } catch (problem) {
        if (problem.status >= 400 && problem.status < 500)
          keys.current.delete(signature);
        throw problem;
      }
      keys.current.delete(signature);
      onSaved?.();
      setSelected(result);
      setNotice("Demande enregistrée.");
      try {
        setItems(await api(session.auth, listPath(filter)));
      } catch {
        setError(
          "Sauvegarde réussie. Actualisez la liste pour afficher les changements.",
        );
      }
    });
  }

  return (
    <>
      <header className="top">
        <div className="top-inner">
          <div>
            <span className="brand">BORÉALE</span>
            <h1>Demandes de service</h1>
          </div>
          {session && (
            <div className="identity">
              <span>{profiles[session.actor.id]}</span>
              <button
                type="button"
                className="secondary"
                disabled={busy}
                onClick={logout}
              >
                Se déconnecter
              </button>
            </div>
          )}
        </div>
      </header>
      <main>
        {busy && (
          <p role="status" className="message">
            Opération en cours…
          </p>
        )}
        {error && (
          <p role="alert" className="message error">
            {error}
          </p>
        )}
        {notice && !busy && (
          <p role="status" className="message success">
            {notice}
          </p>
        )}
        {!session ? (
          <Login onLogin={login} busy={busy} />
        ) : (
          <fieldset className="workspace" disabled={busy} aria-busy={busy}>
            <div className="left">
              <section className="card" aria-label="Liste des demandes">
                <h2>Demandes</h2>
                <div className="filters">
                  <label>
                    État
                    <select
                      value={filter}
                      onChange={(event) => changeFilter(event.target.value)}
                    >
                      <option value="">Tous</option>
                      {Object.entries(labels).map(([value, label]) => (
                        <option key={value} value={value}>
                          {label}
                        </option>
                      ))}
                    </select>
                  </label>
                  <button
                    type="button"
                    className="secondary"
                    onClick={() => changeFilter(filter)}
                  >
                    Actualiser
                  </button>
                </div>
                {items.length ? (
                  <ul className="request-list">
                    {items.map((item) => (
                      <li key={item.id}>
                        <button
                          type="button"
                          className="request"
                          onClick={() => showRequest(item.id)}
                          aria-pressed={selected?.id === item.id}
                        >
                          <span>{item.title}</span>
                          <Status value={item.status} />
                        </button>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="hint">Aucune demande dans cette liste.</p>
                )}
                <form
                  className="lookup"
                  onSubmit={(event) => {
                    event.preventDefault();
                    showRequest(new FormData(event.currentTarget).get("id"));
                  }}
                >
                  <label>
                    Identifiant de la demande
                    <input name="id" placeholder="REQ-…" required />
                  </label>
                  <button className="secondary">Consulter</button>
                </form>
              </section>
              {session.actor.role === "EMPLOYEE" && (
                <form
                  className="card"
                  onSubmit={(event) => {
                    event.preventDefault();
                    const form = event.currentTarget;
                    const { title, description } = Object.fromEntries(
                      new FormData(form),
                    );
                    execute("/requests", { title, description }, () =>
                      form.reset(),
                    );
                  }}
                >
                  <h2>Nouvelle demande</h2>
                  <label>
                    Titre
                    <input name="title" maxLength={120} required />
                  </label>
                  <label>
                    Description
                    <textarea name="description" maxLength={2000} required />
                  </label>
                  <button>Créer la demande</button>
                </form>
              )}
            </div>
            {selected ? (
              <RequestDetails
                key={selected.id}
                item={selected}
                actor={session.actor}
                execute={execute}
              />
            ) : (
              <section className="card empty">
                <h2>Détail de la demande</h2>
                <p className="hint">
                  Ouvrez une demande dans la liste ou consultez son identifiant.
                </p>
              </section>
            )}
          </fieldset>
        )}
      </main>
    </>
  );
}

createRoot(document.getElementById("root")).render(<App />);
