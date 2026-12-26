# Inventory & Order Management System
## מערכת לניהול מלאי והזמנות

## תיאור קצר
מערכת Backend בפייתון לעסק קטן. המערכת מנהלת מוצרים, לקוחות, הזמנות ותנועות מלאי, ומפיקה דוחות וגרפים.
המערכת נחשפת כ-API באמצעות FastAPI ושומרת את הנתונים במסד SQLite.

## מטרת המערכת
לאפשר לבעל העסק לנהל את המוצרים והמלאי, לנהל לקוחות, ליצור הזמנות, לעקוב אחר מכירות ולהפיק דוחות סטטיסטיים.

## יכולות מרכזיות
- **מוצרים:** הוספה, הצגה, הצגה לפי ID, עדכון, מחיקה, חיפוש לפי שם, סינון לפי קטגוריה וטווח מחירים, מיון לפי מחיר או כמות, מוצרים במלאי נמוך.
- **לקוחות:** הוספה, הצגה, הצגה לפי ID, עדכון, מחיקה, חיפוש לפי שם, הזמנות של לקוח.
- **הזמנות:** יצירת הזמנה עם כמה מוצרים, הצגה, הצגה לפי ID, עדכון סטטוס, ביטול, חישוב סכום כולל בשרת, סינון לפי תאריך ולפי סטטוס.
- **מלאי:** הוספה והפחתה של כמות, מצב המלאי, מוצרים שאזלו, מוצרים מתחת למינימום, היסטוריית תנועות.
- **דוחות:** סך המכירות, מספר ההזמנות, הזמנות לפי סטטוס, המוצרים הנמכרים ביותר, המוצרים עם ההכנסות הגבוהות ביותר, מכירות לפי חודש, ממוצע הזמנה, מלאי נמוך, הכנסות לפי קטגוריה, 3 גרפים.
- **ייבוא וייצוא:** ייבוא מוצרים מ-CSV ולקוחות מ-JSON, ייצוא מוצרים ל-CSV, הזמנות ל-Excel ודוח מכירות ל-CSV.

## מבנה התיקיות
```text
inventory_management/
├── main.py                  יצירת האפליקציה, חיבור ה-Routers וטיפול בשגיאות
├── database/
│   ├── connection.py        חיבור ל-SQLite ו-Transaction
│   ├── database_setup.py    יצירת הטבלאות בהפעלה
│   └── queries.py           כל שאילתות ה-SQL
├── models/                  המחלקות: Product, Customer, Order, OrderItem, InventoryTransaction
├── schemas/                 מודלי Pydantic: Create / Update / Response
├── services/                הלוגיקה העסקית: ProductService, CustomerService, OrderManager, InventoryManager, ReportService
├── routers/                 ה-Endpoints של FastAPI
├── utils/                   validators, exceptions, logger
├── analytics/
│   ├── data_analyzer.py     ReportGenerator - ניתוח עם Pandas ו-NumPy
│   └── charts.py            גרפים עם Matplotlib
├── exports/                 קבצי CSV ו-Excel שיוצאו, והגרפים בתיקייה charts
├── logs/app.log             קובץ הלוג
├── data/                    inventory.db וקובצי נתונים לדוגמה
├── requirements.txt
└── README.md
```

## טכנולוגיות וספריות
Python 3.10 ומעלה, FastAPI, Uvicorn, Pydantic, SQLite (הספרייה המובנית sqlite3), Pandas, NumPy, Matplotlib, openpyxl.

## הוראות התקנה
```bash
cd inventory_management
pip install -r requirements.txt
```

## הוראות הפעלה
```bash
uvicorn main:app --reload
```
ואז לפתוח בדפדפן את הכתובת: http://127.0.0.1:8000/docs

הטבלאות נוצרות אוטומטית בהפעלה. המסד `data/inventory.db` כבר מכיל נתוני דוגמה.

## Endpoints מרכזיים

| Method | Endpoint | פעולה |
|---|---|---|
| GET | /products?sort_by=price | כל המוצרים, עם מיון לפי price או quantity |
| GET | /products/{product_id} | מוצר בודד |
| POST | /products | הוספת מוצר |
| PUT | /products/{product_id} | עדכון מוצר |
| DELETE | /products/{product_id} | מחיקת מוצר |
| GET | /products/search?name=&category=&min_price=&max_price= | חיפוש וסינון מוצרים |
| GET | /products/low-stock | מוצרים במלאי נמוך |
| GET | /customers | כל הלקוחות |
| GET | /customers/{customer_id} | לקוח בודד |
| POST | /customers | הוספת לקוח |
| PUT | /customers/{customer_id} | עדכון לקוח |
| DELETE | /customers/{customer_id} | מחיקת לקוח |
| GET | /customers/search?name= | חיפוש לקוח לפי שם |
| GET | /customers/{customer_id}/orders | הזמנות של לקוח |
| GET | /orders?status=&order_date= | כל ההזמנות, עם סינון לפי סטטוס ותאריך |
| GET | /orders/{order_id} | הזמנה בודדת |
| POST | /orders | יצירת הזמנה |
| PATCH | /orders/{order_id}/status | עדכון סטטוס |
| POST | /orders/{order_id}/cancel | ביטול הזמנה |
| GET | /inventory | מצב המלאי |
| POST | /inventory/{product_id}/add?quantity= | הוספת מלאי |
| POST | /inventory/{product_id}/remove?quantity= | הפחתת מלאי |
| GET | /inventory/out-of-stock | מוצרים שאזלו |
| GET | /inventory/below-minimum | מוצרים מתחת למינימום |
| GET | /inventory/transactions | היסטוריית תנועות |
| GET | /reports/summary | סיכום: סך מכירות, מספר הזמנות, הזמנות לפי סטטוס, ממוצע הזמנה |
| GET | /reports/top-products | הנמכרים ביותר וההכנסות הגבוהות ביותר |
| GET | /reports/monthly-sales | מכירות לפי חודש |
| GET | /reports/categories | הכנסות לפי קטגוריה |
| GET | /reports/low-stock | מוצרים במלאי נמוך |
| POST | /reports/charts | יצירת 3 הגרפים בתיקייה exports/charts |
| GET | /reports/export | ייצוא דוח המכירות ל-CSV |
| POST | /products/import | ייבוא מוצרים מ-CSV |
| POST | /customers/import | ייבוא לקוחות מ-JSON |
| GET | /products/export | ייצוא מוצרים ל-CSV |
| GET | /orders/export | ייצוא הזמנות ל-Excel |

## דוגמאות לבקשות API

הוספת מוצר:
```http
POST /products
{"name": "Keyboard", "description": "USB keyboard", "category": "Electronics", "price": 149.9, "quantity": 40, "minimum_stock": 10}
```

יצירת הזמנה (הסכום הכולל מחושב בשרת):
```http
POST /orders
{"customer_id": 1, "items": [{"product_id": 1, "quantity": 2}, {"product_id": 6, "quantity": 5}]}
```

עדכון סטטוס:
```http
PATCH /orders/1/status
{"status": "CONFIRMED"}
```

הוספת מלאי:
```http
POST /inventory/1/add?quantity=20
```

## קודי HTTP
200 הצלחה, 201 נוצר, 204 נמחק, 400 נתונים או קובץ לא תקינים, 404 לא נמצא, 409 התנגשות (מלאי לא מספיק, דוא"ל קיים, מעבר סטטוס לא חוקי, מחיקה שאסורה), 422 שגיאת ולידציה של Pydantic.
