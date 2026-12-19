"""Start with python -m streamlit run streamlit_app/app.py."""
import streamlit as st

st.set_page_config(page_title="Olist Analytics Platform", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")

overview = st.Page("pages/executive_overview.py", title="Executive Overview",
                   icon=":material/dashboard:", default=True)
sales = st.Page("pages/sales_product.py", title="Sales & Product Analytics",
                icon=":material/shopping_cart:")
customers = st.Page("pages/customer_seller.py", title="Customer & Seller Analytics",
                    icon=":material/groups:")
geography = st.Page("pages/geography.py", title="Geographical & Trade Analytics",
                    icon=":material/public:")
logistics = st.Page("pages/logistics.py", title="Logistics & Customer Satisfaction",
                    icon=":material/local_shipping:")
explorer = st.Page("pages/data_explorer.py", title="Data Explorer", icon=":material/table_view:")
validation = st.Page("pages/data_validation.py", title="Data Validation", icon=":material/verified:")
navigation = st.navigation([overview, sales, customers, geography, logistics, explorer, validation],
                           position="hidden")

# The project theme supplies the sidebar colors and active navigation state.
with st.sidebar:
    st.html("""
    <div style="padding:0 0 1rem;border-bottom:1px solid #48617c">
      <div style="font-size:.72rem;letter-spacing:.14em;font-weight:700;color:#80e0cd">OLIST MARKETPLACE</div>
      <div style="font-size:1.4rem;font-weight:700;color:white;line-height:1.35">Sales Analytics</div>
    </div>
    """)
    st.caption("ANALYTICS")
    st.page_link(overview, label="Overview")
    st.page_link(sales, label="Sales & Products")
    st.page_link(customers, label="Customers & Sellers")
    st.page_link(geography, label="Geography & Trade")
    st.page_link(logistics, label="Delivery & Reviews")
    st.caption("DATA MANAGEMENT")
    st.page_link(explorer)
    st.page_link(validation)
    st.html('<div style="border-top:1px solid #48617c"></div>')

navigation.run()
