# eCommerce Part 2: API usage

Follow README.md to configure the database, migrate and start the application.
Create a vendor account through /register/vendor/ and a buyer through
/register/buyer/. Use unique email addresses. The API uses those same accounts.

## PowerShell examples

Run in a second PowerShell terminal while the server is running. Credentials stay
in memory and are not embedded in these commands. Basic authentication is used
only against localhost here; a remote service must use HTTPS.

```powershell
$apiCredential = Get-Credential -Message "Enter your vendor account credentials"
$apiPair = "{0}:{1}" -f $apiCredential.UserName, $apiCredential.GetNetworkCredential().Password
$apiEncoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($apiPair))
$apiHeaders = @{ Authorization = "Basic $apiEncoded" }
Remove-Variable apiCredential, apiPair, apiEncoded

$storeBody = @{ name = "WWE API Store"; description = "Created through the API" } | ConvertTo-Json
$createdStore = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/stores/create/" -Method Post -Headers $apiHeaders -ContentType "application/json" -Body $storeBody
$createdStore | ConvertTo-Json

$productBody = @{ store_id = $createdStore.id; name = "WWE Cap"; description = "Black cap"; price = "150.00"; stock = 10 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/products/create/" -Method Post -Headers $apiHeaders -ContentType "application/json" -Body $productBody

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/vendors/$($createdStore.vendor)/stores/" -Headers $apiHeaders | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/stores/$($createdStore.id)/products/" -Headers $apiHeaders | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/reviews/" -Headers $apiHeaders | ConvertTo-Json -Depth 5

Remove-Variable apiHeaders, storeBody, productBody, createdStore
```

Repeat the read requests using buyer credentials to check both roles. Buyer POST
requests must be denied. A vendor cannot add products to another vendor's store.
Review responses can be empty until a buyer leaves a review through a product page.

## Reddit page

Open http://127.0.0.1:8000/reddit/ or select WWE Reddit Feed in the navigation.
When Reddit allows the request, each post displays its title, author and original
link. An unavailable feed shows a message. Automated tests mock the external HTTP
response so tests remain repeatable without a network connection.

## Test commands

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The inherited Part 1 tests and Part 2 tests are discovered together.
