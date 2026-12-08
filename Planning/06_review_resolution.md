# eCommerce Part 2: Review corrections

| Assessor feedback | Resolution |
| --- | --- |
| Thin sequence diagram | Twelve separate labelled sequences cover CRUD for Store, Product and Review; editable PlantUML sources accompany the PDF. |
| Clone-first setup | README starts with git clone and cd, then creates myenv inside the cloned root. GITHUB_SETUP.md explains publication; the author must provide the actual repository URL. |
| Direct review retrieval | Reviews navigation opens /reviews/ with product, store, buyer, rating and verified status. |
| Vendor Stores / Products entries | Both entries appear after vendor login. Store selection displays only its products; own management remains in the dashboard. |
| Buyer Vendors / Stores / Products entries | Vendor directory leads to vendor stores and then store products. Direct Stores and Products lists are also available. |

New navigation and review-ownership regression tests are in
a test module named test_catalogue_navigation.py. Existing Part 1 and Part 2 tests
remain included. Reddit behaviour is retained as praised in the latest review;
the previous 403 evidence remains included and is not represented as live success.
