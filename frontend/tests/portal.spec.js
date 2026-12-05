import { expect, test } from "@playwright/test";

async function connect(page, profile) {
  await page.getByLabel("Profil").selectOption(profile);
  await page.getByLabel("Mot de passe").fill("demo-tp2");
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(
    page.getByRole("button", { name: "Se déconnecter" }),
  ).toBeVisible();
}

test("affiche la panne et les refus, puis traite la demande après nouvelle tentative", async ({
  page,
}) => {
  await page.goto("/");
  await connect(page, "laura");

  const title = "Pas de connexion Internet";
  const keys = [];
  page.on("request", (request) => {
    if (
      request.method() === "POST" &&
      request.url().endsWith("/api/requests")
    ) {
      keys.push(request.headers()["idempotency-key"]);
    }
  });

  await page.getByLabel("Titre", { exact: true }).fill(title);
  await page.getByLabel("Description").fill("Wi-Fi absent depuis 8 h 30.");
  await page.getByRole("button", { name: "Créer la demande" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "Enregistrement indisponible",
  );
  await expect(
    page.getByText("Aucune demande dans cette liste."),
  ).toBeVisible();
  await page.getByRole("button", { name: "Créer la demande" }).click();
  const detail = page.getByRole("article", { name: "Détail de la demande" });
  await expect(detail.getByRole("heading", { name: title })).toBeVisible();
  expect(keys).toHaveLength(2);
  expect(keys[1]).toBe(keys[0]);
  const requestID = await detail.locator("dd").first().innerText();

  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await connect(page, "hugo");
  await page.getByLabel("Identifiant de la demande").fill(requestID);
  await page.getByRole("button", { name: "Consulter" }).click();
  await expect(page.getByRole("alert")).toContainText("Accès refusé");
  await expect(detail).toHaveCount(0);

  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await connect(page, "claudia");
  await page.getByRole("button", { name: title }).click();
  await page.getByRole("button", { name: "Affecter à Marc" }).click();
  await expect(detail.getByText("Affectée")).toBeVisible();

  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await connect(page, "marc");
  await page.getByRole("button", { name: title }).click();
  await page.getByRole("button", { name: "Commencer le traitement" }).click();
  await expect(detail.getByText("En cours")).toBeVisible();
  await page
    .getByLabel("Note interne", { exact: true })
    .fill("Diagnostic fictif");
  await page.getByRole("button", { name: "Ajouter la note" }).click();
  await expect(detail.getByText("Diagnostic fictif")).toBeVisible();
  await page.getByRole("button", { name: "Déclarer résolue" }).click();
  await expect(detail.getByText("Résolue")).toBeVisible();

  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await connect(page, "claudia");
  await page.getByRole("button", { name: title }).click();
  await page.getByRole("button", { name: "Fermer la demande" }).click();
  await expect(detail.getByText("Fermée")).toBeVisible();

  await page.getByRole("button", { name: "Se déconnecter" }).click();
  await connect(page, "laura");
  await page.getByLabel("État").selectOption("CLOSED");
  await page.getByRole("button", { name: title }).click();
  await expect(detail.getByText("Fermée")).toBeVisible();
  await expect(
    detail.getByRole("heading", { name: "Notes internes" }),
  ).toHaveCount(0);
});
