# HTTP contract
Use Host values from DEPLOYMENT.md. No host management endpoints exist.

|Service|Request|Result|
|---|---|---|
|All origins|GET /health|200, plain ok on website or JSON status and service on Flask|
|Portal|GET /login|HTML form with CSRF field|
|Portal|POST /login|name, password, csrf as form fields. 302 on success, 401 on failure|
|Portal|POST /logout|csrf, revokes the active session and redirects|
|Portal|GET /|authenticated document list|
|Portal|GET /documents/{integer}|authorized attachment, 403 wrong role, 404 missing|
|Portal|GET /audit|administrator HTML, 403 other employees|
|Dashboard|GET /|report HTML, 503 on unreadable JSON|

Anonymous protected requests return 401. Missing or incorrect form token returns 400. Retain cookies across requests and fetch a new token after login. Dashboard health confirms process availability even if evidence has expired.
