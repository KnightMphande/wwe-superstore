# eCommerce Part 2: Validation

## Revised package checks - 8 December 2026

Environment: Python 3.12, Django 5.2 and SQLite.
- Django system check: no issues.
- Migration consistency check: no changes detected.
- All 41 tests passed: 31 inherited tests plus 10 catalogue/review tests.
- Expanded sequence diagram: 12 pages, covering CRUD for stores, products and reviews.

The new tests check direct menu links, the buyer and vendor catalogue journey,
parent filtering, direct review retrieval, empty states, missing parents,
authentication, review edit verification and owner-only deletion.

## Prior local verification

The author passed the previous 31 tests locally on Django 6.1 on 6 December 2026.
Migrations were up to date and Django reported no issues. The 10 newly added tests
have not yet been run on the author's MariaDB setup; run all 41 before resubmission.
SQLite does not validate MariaDB row-locking behaviour.

## Reddit evidence

Live Reddit requests returned HTTP 403. See REDDIT_ACCESS_EVIDENCE.md and
reddit_403_evidence.png. Automated Reddit tests mock responses and do not claim
live retrieval. The Reddit implementation is retained from the reviewed version.

## Repository publication

No GitHub repository has yet been supplied. Follow GITHUB_SETUP.md to publish
this project, add its real URL to README.md and repo.txt, then commit and push.
The clone instructions use a fixed destination folder and create myenv inside it.
Repository publication and reviewer access remain author verification steps.

## Manual browser checks

1. Register or log in as a buyer; use Vendors -> a vendor -> a store -> product.
2. Confirm Stores and Products also work as direct menu entries.
3. Log in as a vendor; confirm Stores, Products and Reviews are direct menu items.
4. Open Reviews to see ratings/comments without opening individual products.
5. As the review's buyer, edit and delete it; as a vendor, confirm no delete action.
6. Use the dashboard to manage only the signed-in vendor's stores and products.
