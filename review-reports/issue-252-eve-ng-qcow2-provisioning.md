# Revue de code — Issue #252, provisioning EVE-NG QCOW2

## Métadonnées

- Cible : `fix/eve-ng-qcow2-provisioning`
- Type : branche
- Date : 2026-11-30
- Base exacte : `bd739c3559bfa641757e5954b2c204d452bc3303`
- Tête exacte examinée : `7bca369501545d7a34e8b3009fa713aa3ba8fc2f`
- Portée : `provision_eve`, ses tests, les exemples et le guide EOS, ainsi que les artefacts Speckit de l’issue #252. Les changements préexistants du checkout partagé et le scaffold Speckit temporaire sont exclus.
- Worktree : `review-issue-252-eve-ng-qcow2-provisioning`, `/Users/tom/.gitbutler-worktrees/eos-downloader/review-issue-252-eve-ng-qcow2-provisioning`
- Nettoyage : worktree de revue retiré après les vérifications ; branche locale de revue conservée.
- Rapport : `review-reports/issue-252-eve-ng-qcow2-provisioning.md`

## Synthèse et verdict

**Verdict : INCOMPLETE**

La copie directe des images QCOW2, la conservation de la source, le dry-run et le chemin VMDK sont couverts et validés. Aucun finding confirmé. Le test de déploiement local `mike deploy` de la CI documentation n’a pas été exécuté : le workflow crée un commit Git local puis lance `git reset --soft`, ce qui n’est pas autorisé par les consignes GitButler du dépôt. Le build strict MkDocs, lui, a réussi.

## Périmètre et approche

- Résumé : les sources `.qcow2` sont copiées vers `hda.qcow2` sans `qemu-img` et restent disponibles ; les sources VMDK gardent la conversion existante.
- Composants et langages : Python, tests pytest, Markdown et artefacts de spécification Speckit.
- Dimensions examinées : comportement, compatibilité VMDK, dry-run, erreurs de copie, permissions EVE-NG, maintenabilité, tests, documentation et impact opérationnel.
- Dimensions non applicables : aucune modification d’authentification, d’autorisation, de réseau ou de dépendances.
- Révisions comparées : `bd739c3559bfa641757e5954b2c204d452bc3303` → `7bca369501545d7a34e8b3009fa713aa3ba8fc2f`, dans un worktree distinct.

## Findings

Aucun finding confirmé.

## Recommandations facultatives

Aucune.

## Résultats des tests

| Composant et langage | Source de la commande | Répertoire | Commande exacte | Statut | Code de sortie | Limites ou variantes CI |
|---|---|---|---|---|---:|---|
| Qualité Python, 3.10.20 | `Makefile` (`check`) et `.github/workflows/pr-management.yml` | racine | `make check` | PASS | 0 | Flake8, pylint, mypy et 591 tests. |
| Qualité Python, 3.11.15 | `Makefile` (`check`) et `.github/workflows/pr-management.yml` | racine | `make check` | PASS | 0 | Flake8, pylint, mypy et 591 tests. |
| Qualité Python, 3.12.13 | `Makefile` (`check`) et `.github/workflows/pr-management.yml` | racine | `make check` | PASS | 0 | Flake8, pylint, mypy et 591 tests. |
| Qualité Python, 3.13.13 | `Makefile` (`check`) et `.github/workflows/pr-management.yml` | racine | `make check` | PASS | 0 | Flake8, pylint, mypy et 591 tests. |
| Compilation Python, 3.10 à 3.13 | `.github/workflows/pr-management.yml` | racine | `uv run python -m py_compile $(git ls-files '*.py')` | PASS | 0 | Exécuté sur les quatre versions CI ; cache bytecode dirigé vers `/private/tmp`. |
| Synchronisation des versions Python | `.github/workflows/pr-management.yml` | racine | `uv run python .github/scripts/check-python-versions.py` | PASS | 0 | Python 3.11.15. |
| Hooks pre-commit | `.pre-commit-config.yaml` | racine | `uv run pre-commit run --files eos_downloader/logics/download.py` | PASS | 0 | Exécuté sur Python 3.11.15 pour le fichier source modifié. |
| Formatage Python | `coder-python` et `.pre-commit-config.yaml` | racine | `uv run black --check eos_downloader/logics/download.py tests/unit/logics/test_download.py` | PASS | 0 | Python 3.11.15. |
| Documentation MkDocs | `Makefile` (`docs-build`) et `.github/workflows/documentation.yml` | racine | `make docs-build` | PASS | 0 | Build strict terminé sur Python 3.11.15. |
| Couverture et rapport JSON | `.github/workflows/pr-management.yml` | racine | `uv run pytest --cov=eos_downloader --cov-report=term-missing --cov-report=json --cov-branch tests/` | PASS | 0 | Python 3.13.13 ; 591 tests, couverture totale de 96,21 %. Le JSON a été écrit dans `/private/tmp`. |
| Déploiement local de documentation avec Mike | `.github/workflows/documentation.yml` | racine | `uv run mike deploy test-build test` puis `uv run mike list` | BLOCKED | — | Le job CI effectue aussi `git reset --soft HEAD~1` ; cette écriture Git n’a pas été lancée depuis l’agent. |

## Limites et blocages

- La revue n’inclut pas le test de déploiement local Mike, car le workflow effectue un commit et une réinitialisation Git bruts. La CI du PR exécutera cette étape dans son environnement prévu.
- Le premier build strict a rencontré les restrictions d’écriture du worktree et de résolution DNS ; relancé avec accès aux inventaires publics MkDocs et au dossier de sortie, il a réussi.
- Le premier essai de `make check` sous Python 3.10 utilisait un environnement sans installation du projet et a échoué à la collecte. Après installation selon la commande CI `uv sync --frozen --extra dev`, les quatre suites `make check` ont réussi. Aucun de ces deux échecs de préparation n’est attribué au patch.
