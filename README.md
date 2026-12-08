# WWE Superstore — eCommerce Part 2

WWE Superstore is a Django eCommerce application with separate buyer and vendor
accounts. Vendors can manage multiple stores and their products. Buyers can
browse products, keep a session-based cart, checkout, receive an invoice email,
view previous orders, and leave verified or unverified product reviews.

## Main features

- Buyer and vendor registration and login
- Unique email validation during registration
- Multiple stores per vendor
- Product management with image uploads and stock tracking
- Session-based shopping cart
- Checkout with stock updates and console-based invoice emails
- Order history and order details
- Verified and unverified buyer reviews
- Expiring password-reset links
- Authenticated REST API endpoints
- MariaDB/MySQL database backend

## Requirements

- Python 3.14 (matching the supplied dependency versions)
- MariaDB or MySQL
- Git
- PowerShell on Windows for the commands below

## 1. Clone the project

Install Git and open PowerShell in the directory where you keep projects.
The repository URL must be supplied by the project author before publication.
Copy that URL when prompted; the command uses a fixed destination folder so the
following steps work regardless of the GitHub repository name.

```powershell
$repoUrl = Read-Host "Paste the GitHub repository URL supplied with this project"
git clone $repoUrl wwe-superstore
cd .\wwe-superstore
```

The repository root must contain `manage.py`, `requirements.txt`, `store/` and
`wwe_store/`. The next step creates `myenv` inside this cloned project.

## 2. Create and activate a virtual environment

```powershell
python -m venv myenv
myenv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the current window and then
activate the environment again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
myenv\Scripts\Activate.ps1
```

## 3. Install the dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Create the MySQL database

Sign in to MySQL. The command will ask for the MySQL root password:

```powershell
mysql -u root -p
```

Paste these SQL commands into the MySQL prompt:

```sql
CREATE DATABASE wwe_store_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
EXIT;
```

## 5. Configure the database for this PowerShell session

Replace `YOUR_MYSQL_PASSWORD` with the password entered in the previous step:

```powershell
$env:MYSQL_DATABASE = "wwe_store_db"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD"
$env:MYSQL_HOST = "localhost"
$env:MYSQL_PORT = "3306"
```

The variables only apply to the current PowerShell window. This keeps database
credentials out of the submitted source code.

## 6. Create the database tables

```powershell
python manage.py migrate
```

## 7. Check and test the application

```powershell
python manage.py check
python manage.py test
```

For a quick isolated test without MySQL, use Django's optional SQLite test
configuration. The generated `db.sqlite3` file is local only and is ignored by
Git:

```powershell
$env:USE_SQLITE = "1"
python manage.py test
Remove-Item Env:USE_SQLITE
```

## 8. Create an administrator account (optional)

```powershell
python manage.py createsuperuser
```

Follow the prompts to choose the username, email address, and password.

## 9. Start the development server

```powershell
python manage.py runserver
```

Keep PowerShell open and visit:

```text
http://127.0.0.1:8000/
```

The root address opens the product catalogue. Stop the server with `Ctrl + C`.

## Email behaviour

Development emails are printed in the PowerShell window instead of being sent
through a live email provider. This applies to invoices and password-reset
messages. Copy the password-reset URL printed in the terminal and paste it into
the browser to test the reset flow.

## Useful routes

| Page | Address |
| --- | --- |
| Product catalogue | `http://127.0.0.1:8000/` |
| Buyer registration | `http://127.0.0.1:8000/register/buyer/` |
| Vendor registration | `http://127.0.0.1:8000/register/vendor/` |
| Login | `http://127.0.0.1:8000/login/` |
| Password reset | `http://127.0.0.1:8000/password-reset/` |
| Admin | `http://127.0.0.1:8000/admin/` |

## Submission notes

Do not submit `myenv`, `__pycache__`, `staticfiles`, `.env`, or `db.sqlite3`.
They are generated locally or may contain machine-specific data. The committed
migrations and this README provide everything required to recreate the project.

## Part 2 extensions

This submission builds on the corrected Part 1 application. API planning is in
`Planning/05_api_design.md`; the sequence diagram is
`ecommerce_part_2_sequence_diagram.pdf`. See `API_USAGE.md` for endpoint details,
copy-and-paste PowerShell requests and the Reddit browser workflow.

Run `python manage.py test` to discover the Part 1 and Part 2 regression tests.
The Reddit integration tests use mocked HTTP responses; open `/reddit/` to check
live availability separately. A live Reddit service restriction may produce the
feed-unavailable message even when the integration is configured correctly.

## Catalogue navigation

After login, buyers and vendors have direct **Vendors**, **Stores**, **Products**
and **Reviews** menu links. The vendor directory links to each vendor's stores;
selecting a store lists only that store's products. The Stores entry also lists
all stores directly. Products provides the complete catalogue. Reviews lists
available reviews with the product, store, buyer, rating and verification status,
so vendors do not need to open individual products to find feedback.

The vendor dashboard remains the place to manage owned stores and products.
Browsing a different vendor's catalogue does not permit editing it. Buyers can
edit their own reviews through the Reviews list and delete them after confirmation.
Vendors can read reviews but cannot modify or delete buyer feedback.

| Browser route | Purpose |
| --- | --- |
| `/vendors/` | Vendor directory |
| `/vendors/<id>/stores/` | Selected vendor profile's stores |
| `/stores/` | All stores |
| `/stores/<id>/products/` | Products in one store |
| `/products/` | Complete product catalogue |
| `/reviews/` | Direct review listing |
| `/reviews/<id>/delete/` | Buyer-owned review deletion confirmation |

The expanded sequence diagram contains 12 CRUD sequences for stores, products
and reviews. It distinguishes existing JSON API operations from browser form
operations; it does not imply that every browser operation has a JSON endpoint.
Editable PlantUML sources are in `Planning/sequence_sources/`.
