import streamlit as st
import pandas as pd, os

st.set_page_config(page_title="ShopInsight AI", page_icon="🛒", layout="wide")
PRODUCTS=["Photo Frame","Scented Candle","Throw Pillow","Cutting Board","Non-stick Pan","Chef Knife","Resistance Bands","Water Bottle","Yoga Mat","Notebook","Pen Set","Coffee Mug","Storage Box","Desk Lamp","Phone Case","T-shirt","Jeans","Backpack","Headphones","USB Cable","Wall Art","Plant Pot","Face Cream","Shampoo","Hand Wash","Tea","Coffee","Cookies","Chocolate","Cooking Spoon","Plate Set","Glass Set","Lunch Box","Travel Bag","Socks","Cap","Watch","Keychain","Gift Wrap","Cushion"]

if "logged_in" not in st.session_state: st.session_state.logged_in=False
if "cart" not in st.session_state: st.session_state.cart=[]
if "recommendations" not in st.session_state: st.session_state.recommendations=[]

def login():
    st.markdown("<h1 style='text-align:center'>🛒 ShopInsight AI</h1>",unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>Smart E-Commerce Analytics Platform</p>",unsafe_allow_html=True)
    _,c,_=st.columns([1,2,1])
    with c:
        st.subheader("🔐 Welcome Back")
        u=st.text_input("Username"); p=st.text_input("Password",type="password")
        if st.button("🔑 Login",use_container_width=True):
            if u=="admin" and p=="1234": st.session_state.logged_in=True; st.rerun()
            else: st.error("Invalid username or password")
        st.info("Demo: admin / 1234")

def load():
    return pd.read_csv("data/transactions.csv") if os.path.exists("data/transactions.csv") else pd.DataFrame()

def dashboard():
    st.title("🏠 Dashboard"); df=load()
    if df.empty: st.warning("Run the data-generation script first."); return
    a,b,c,d=st.columns(4)
    a.metric("💰 Revenue",f"₹{df.TotalPrice.sum():,.0f}"); b.metric("🧾 Orders",f"{df.InvoiceNo.nunique():,}")
    c.metric("👥 Customers",f"{df.CustomerID.nunique():,}"); d.metric("📦 Products",f"{df.Description.nunique():,}")
    st.subheader("📈 Top Product Revenue"); st.bar_chart(df.groupby("Description").TotalPrice.sum().sort_values(ascending=False).head(10))
    st.subheader("🔔 Alerts"); st.info(f"⭐ {df.CustomerID.nunique()} customers available for analysis.")

def sales():
    st.title("📊 Sales Analytics"); df=load()
    if df.empty:return
    order=df.groupby("InvoiceNo").TotalPrice.sum()
    a,b,c=st.columns(3); a.metric("Revenue",f"₹{df.TotalPrice.sum():,.0f}"); b.metric("Orders",len(order)); c.metric("Average Order",f"₹{order.mean():,.0f}")
    st.subheader("🏆 Top Products"); st.dataframe(df.groupby("Description").agg(Revenue=("TotalPrice","sum"),Quantity=("Quantity","sum"),Orders=("InvoiceNo","nunique")).sort_values("Revenue",ascending=False).head(20),use_container_width=True)

def customers():
    st.title("👥 Customer Analytics"); df=load()
    if df.empty:return
    cid=st.text_input("Customer ID")
    if cid:
        try:x=df[df.CustomerID==int(cid)]
        except:x=pd.DataFrame()
        if x.empty: st.warning("Customer not found."); return
        a,b,c=st.columns(3); a.metric("Orders",x.InvoiceNo.nunique()); b.metric("Spending",f"₹{x.TotalPrice.sum():,.0f}"); c.metric("Products",x.Description.nunique()); st.dataframe(x,use_container_width=True)
    else:st.info("Enter a Customer ID to search.")

def products():
    st.title("📦 Product Analytics"); df=load()
    if df.empty:return
    q=st.text_input("Search Product"); x=df if not q else df[df.Description.str.contains(q,case=False,na=False)]
    st.dataframe(x.groupby("Description").agg(Revenue=("TotalPrice","sum"),Quantity=("Quantity","sum"),Orders=("InvoiceNo","nunique")).sort_values("Revenue",ascending=False),use_container_width=True)

def purchase():
    st.title("🛍️ Enter Purchase"); customer=st.text_input("Customer ID",key="pcustomer"); product=st.selectbox("Product",PRODUCTS); qty=st.number_input("Quantity",1,100,1); price=st.number_input("Price",0.0,100000.0,100.0)
    if st.button("➕ Add Item",use_container_width=True):
        st.session_state.cart.append({"CustomerID":customer or "New","Product":product,"Quantity":qty,"Price":price}); st.success(f"{product} added.")
    if st.session_state.cart:
        st.subheader("🛒 Current Purchase"); st.dataframe(pd.DataFrame(st.session_state.cart),use_container_width=True)
        st.metric("Total",f"₹{sum(x['Quantity']*x['Price'] for x in st.session_state.cart):,.2f}")
        if st.button("🔍 Analyze Purchase"):
            selected={x["Product"] for x in st.session_state.cart}; rec=[]; f="outputs/association_rules.csv"
            if os.path.exists(f):
                for _,r in pd.read_csv(f).sort_values("lift",ascending=False).iterrows():
                    ants={x.strip() for x in str(r.antecedents).split(",")}; cons={x.strip() for x in str(r.consequents).split(",")}
                    if ants.issubset(selected): rec+=list(cons-selected)
                    if len(set(rec))>=5:break
            st.session_state.recommendations=list(dict.fromkeys(rec))[:5]
        if st.button("🗑️ Clear"):st.session_state.cart=[];st.session_state.recommendations=[];st.rerun()
        if st.session_state.recommendations:
            st.subheader("🤖 Recommendations")
            for x in st.session_state.recommendations:st.success("⭐ "+x)

def qr():
    st.title("📷 QR Product Scanner"); st.info("For this demo, enter the product ID stored in the QR code, e.g. PROD008.")
    pid=st.text_input("Scanned Product ID")
    if st.button("🔎 Check Product"):
        n=pid.upper().replace(" ","")
        if n.startswith("PROD") and n[4:].isdigit() and 0<=int(n[4:])-1<len(PRODUCTS):
            name=PRODUCTS[int(n[4:])-1]; st.success("✅ Product Found"); st.write("Product ID:",n); st.write("Product:",name)
        else:st.error("Product ID not found.")

def segmentation():
    st.title("👥 Customer Segmentation")
    if os.path.exists("outputs/customer_segments.csv"): st.dataframe(pd.read_csv("outputs/customer_segments.csv"),use_container_width=True)
    if os.path.exists("outputs/cluster_profiles.csv"): st.dataframe(pd.read_csv("outputs/cluster_profiles.csv"),use_container_width=True)
    if os.path.exists("outputs/customer_segments_pca.png"): st.image("outputs/customer_segments_pca.png",use_container_width=True)

def basket():
    st.title("🛒 Market Basket Analysis"); f="outputs/association_rules.csv"
    if os.path.exists(f):
        x=pd.read_csv(f).sort_values("lift",ascending=False); st.dataframe(x.head(20),use_container_width=True); st.bar_chart(x.head(10)[["lift"]].reset_index(drop=True))
    if os.path.exists("outputs/frequent_itemsets.csv"):st.dataframe(pd.read_csv("outputs/frequent_itemsets.csv"),use_container_width=True)

def insights():
    st.title("💡 Business Insights"); st.success("💎 High-value customers → premium offers and loyalty rewards."); st.info("🛒 Strong association rules → bundle and cross-sell products."); st.warning("💤 Inactive customers → re-engagement campaigns.")

def reports():
    st.title("📥 Reports")
    for n in ["customer_segments.csv","cluster_profiles.csv","frequent_itemsets.csv","association_rules.csv"]:
        p="outputs/"+n
        if os.path.exists(p):st.download_button("📥 Download "+n,pd.read_csv(p).to_csv(index=False),file_name=n,mime="text/csv")

if not st.session_state.logged_in:login()
else:
    st.sidebar.title("🛒 ShopInsight AI")
    page=st.sidebar.radio("Navigation",["🏠 Dashboard","📊 Sales Analytics","👥 Customer Analytics","📦 Product Analytics","📷 QR Product Scanner","🛍️ Enter Purchase","🤖 Recommendations","👥 Customer Segmentation","🛒 Market Basket","💡 Business Insights","📥 Reports"])
    if st.sidebar.button("🚪 Logout"):st.session_state.logged_in=False;st.rerun()
    funcs={"🏠 Dashboard":dashboard,"📊 Sales Analytics":sales,"👥 Customer Analytics":customers,"📦 Product Analytics":products,"📷 QR Product Scanner":qr,"🛍️ Enter Purchase":purchase,"🤖 Recommendations":purchase,"👥 Customer Segmentation":segmentation,"🛒 Market Basket":basket,"💡 Business Insights":insights,"📥 Reports":reports}
    funcs[page]()
