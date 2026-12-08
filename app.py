
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="INVENTORY PRO",
    page_icon="🌿",
    layout="wide"
)

# SAGE & IVORY THEME
st.markdown("""
<style>
.stApp {
    background-color: #F7F6F0;
    color: #26332B;
}
[data-testid="stSidebar"] {
    background-color: #536B5A;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
h1, h2, h3 {
    color: #536B5A;
}
[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #DDEBDD;
}
.stButton button {
    background-color: #536B5A;
    color: white;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)

# SESSION DATA
if "products" not in st.session_state:
    st.session_state.products = [
        {"Name": "Laptop", "Category": "Electronics",
         "Price": 55000, "Quantity": 12},
        {"Name": "Headphones", "Category": "Electronics",
         "Price": 2500, "Quantity": 25},
        {"Name": "Office Chair", "Category": "Furniture",
         "Price": 7000, "Quantity": 8},
        {"Name": "Keyboard", "Category": "Accessories",
         "Price": 1200, "Quantity": 4}
    ]

products = st.session_state.products

# SIDEBAR
st.sidebar.title("🌿 INVENTORY PRO")
st.sidebar.caption("Smart Stock Management")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Products", "Add Product", "Stock Management", "Reports"]
)

st.sidebar.divider()
st.sidebar.caption("INVENTORY PRO v1.0")

# DASHBOARD
if page == "Dashboard":

    st.title("Welcome to Inventory Pro 🌿")
    st.caption("Your business inventory at a glance.")

    df = pd.DataFrame(products)

    total_products = len(df)
    total_stock = int(df["Quantity"].sum()) if not df.empty else 0
    stock_value = int((df["Price"] * df["Quantity"]).sum()) if not df.empty else 0
    low_stock = int((df["Quantity"] <= 5).sum()) if not df.empty else 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Products", total_products)
    c2.metric("Total Stock", total_stock)
    c3.metric("Stock Value", f"₹{stock_value:,}")
    c4.metric("Low Stock Items", low_stock)

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Stock Overview")
        if not df.empty:
            fig = px.bar(
                df,
                x="Name",
                y="Quantity",
                color="Category",
                title="Available Stock"
            )
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Inventory Distribution")
        if not df.empty:
            fig = px.pie(
                df,
                names="Category",
                values="Quantity",
                hole=0.55
            )
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("⚠️ Low Stock Alerts")

    if not df.empty:
        low = df[df["Quantity"] <= 5]
        if low.empty:
            st.success("All products have sufficient stock!")
        else:
            st.warning(f"{len(low)} products need restocking.")
            st.dataframe(low, use_container_width=True)

# PRODUCTS
elif page == "Products":

    st.title("📦 Product Management")
    st.caption("View and manage all inventory products.")

    df = pd.DataFrame(products)

    search = st.text_input("🔍 Search products")

    if not df.empty:
        if search:
            df = df[df["Name"].str.contains(search, case=False)]

        st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("Delete Product")
        names = [p["Name"] for p in products]

        selected = st.selectbox("Select product", names)

        if st.button("Delete Selected Product"):
            st.session_state.products = [
                p for p in products if p["Name"] != selected
            ]
            st.rerun()
    else:
        st.info("No products available.")

# ADD PRODUCT
elif page == "Add Product":

    st.title("➕ Add New Product")
    st.caption("Register a new item in your inventory.")

    with st.form("add_product_form"):

        name = st.text_input("Product Name")
        category = st.selectbox(
            "Category",
            ["Electronics", "Furniture", "Accessories",
             "Clothing", "Groceries", "Other"]
        )

        price = st.number_input("Price (₹)", min_value=0.0)
        quantity = st.number_input(
            "Quantity",
            min_value=0,
            step=1
        )

        submit = st.form_submit_button("Add Product")

        if submit:
            if not name.strip():
                st.error("Please enter a product name.")
            elif any(p["Name"].lower() == name.strip().lower()
                     for p in products):
                st.error("Product already exists.")
            else:
                st.session_state.products.append({
                    "Name": name.strip(),
                    "Category": category,
                    "Price": price,
                    "Quantity": quantity
                })
                st.success(f"{name} added successfully!")
                st.rerun()

# STOCK MANAGEMENT
elif page == "Stock Management":

    st.title("📊 Stock Management")

    if products:
        selected = st.selectbox(
            "Select Product",
            [p["Name"] for p in products]
        )

        product = next(p for p in products if p["Name"] == selected)

        st.metric("Current Stock", product["Quantity"])

        operation = st.radio(
            "Operation",
            ["Stock In", "Stock Out"],
            horizontal=True
        )

        amount = st.number_input(
            "Enter Quantity",
            min_value=1,
            step=1
        )

        if st.button("Update Stock"):
            if operation == "Stock In":
                product["Quantity"] += amount
                st.success("Stock added successfully!")
            elif product["Quantity"] >= amount:
                product["Quantity"] -= amount
                st.success("Stock removed successfully!")
            else:
                st.error("Insufficient stock!")

            st.rerun()
    else:
        st.info("Add products before managing stock.")

# REPORTS
elif page == "Reports":

    st.title("📈 Inventory Reports")

    df = pd.DataFrame(products)

    if not df.empty:
        df["Total Value"] = df["Price"] * df["Quantity"]

        st.metric(
            "Total Inventory Valuation",
            f"₹{df['Total Value'].sum():,.2f}"
        )

        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Inventory Report",
            csv,
            "inventory_report.csv",
            "text/csv"
        )
    else:
        st.info("No inventory data available.")

st.divider()
st.caption("© 2026 INVENTORY PRO | Smart Inventory Management")
