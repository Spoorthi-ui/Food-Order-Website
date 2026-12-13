# Food Zone - Django (HTML + CSS + Django, no JavaScript)

Your Food Ordering Website, now with a Django backend and database.
Your original design (HomePage.css, FoodPage.css, Cart.css) is unchanged.
This version has **no JavaScript**: Django does all the work.

## What Django adds
| Before (HTML/CSS/JS only) | Now (full stack) |
|---|---|
| Food list hard-coded in FoodPage.js | Foods stored in a database, shown by Django templates |
| Checkout only showed an alert | Checkout saves the order in the database |
| No users | Register first, then login; pages open only after login (Django authentication) |
| No order history | "My Orders" page for each user |
| Change food = edit code | Admin panel to add/edit foods and update order status |

The cart is stored by Django in the user's session (not in the browser).
Search/filter, Add to cart, Remove, Clear and Checkout are normal HTML forms.
On Checkout the server looks up the real prices in the database.

## Run it (Windows, from this folder)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed
    python manage.py runserver

Mac/Linux: use `python3` and `source venv/bin/activate`.

Open http://127.0.0.1:8000/

## Logins (created by the seed command)
- Customer: demo / demo123 (or click Register to make your own, then login)
- Admin: admin / admin123 at http://127.0.0.1:8000/admin/

## How access works
A new visitor can only see the **Register** and **Login** pages.
Register first, then login. After login the Home, Food, Cart and My Orders pages open.
If a logged-out user types any other address, they are sent to the Login page.

## Try this
1. Click Register, create an account, then login with it.
2. Open Food, pick a category / search, then click Search. Add some items, open Cart.
3. Click Checkout. You land on My Orders with the saved order.
4. Log in to /admin/ -> Orders: change the status (Placed / Preparing / Delivered).
   The customer sees the new status on My Orders.
5. In /admin/ -> Foods: add a new food or change a price. Refresh the Food page.

## Run the tests
    python manage.py test

## Important files
    manage.py
    foodzone/settings.py       project settings
    shop/models.py             Category, Food, Order, OrderItem
    shop/views.py              pages, cart and checkout
    shop/urls.py               all URLs
    shop/admin.py              admin panel setup
    shop/data/foods.json       your 54 foods, loaded by "python manage.py seed"
    shop/templates/shop/       your HTML pages as Django templates
    shop/static/shop/css/      your CSS (+ extra.css for the new pages)
    shop/tests.py              automated tests

## Use MySQL instead of SQLite (optional)
1. Create a database: `CREATE DATABASE foodzone;`
2. `pip install mysqlclient`
3. Set these, then run migrate and seed again (Windows cmd; use `export` on Mac/Linux):
       set USE_MYSQL=1
       set DB_NAME=foodzone
       set DB_USER=root
       set DB_PASSWORD=yourpassword

## Notes
- Food images are the web links from your original file. If a link stops
  working the picture will be blank; paste a new image link in the admin panel.
- Spelling in food names (e.g. "Chiken") is kept exactly as in your original.
  You can correct them in the admin panel under Foods.
- The secret key and demo passwords are for learning only. Change them before
  putting the site online.
