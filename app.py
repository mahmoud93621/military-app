import streamlit as st
import psycopg2
import pandas as pd
import matplotlib.pyplot as plt

# إعدادات الاتصال بقاعدة البيانات
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="names_db",
        user="postgres",
        password="admin01"  # غير هذا إلى كلمة مرور PostgreSQL الحقيقية
    )

st.set_page_config(page_title="نظام إدارة العسكريين", page_icon="🎖️", layout="wide")
st.markdown("# 🎖️ نظام إدارة العسكريين")
st.markdown("---")

menu = st.sidebar.radio(
    "اختر العملية",
    ["➕ إضافة فرد جديد", "📋 عرض جميع الأفراد", "🔍 بحث متقدم", "🗑️ حذف فرد", "📊 إحصائيات"]
)

# ------------------------------ إضافة فرد جديد
if menu == "➕ إضافة فرد جديد":
    st.subheader("➕ إضافة فرد عسكري جديد")
    name = st.text_input("الاسم الكامل *")
    category = st.selectbox("الفئة *", ["سوري", "لبناني"])
    rank = st.text_input("الرتبة (اختياري)")
    notes = st.text_area("ملاحظات (اختياري)")
    
    if st.button("💾 حفظ البيانات"):
        if name.strip():
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO military_personnel (full_name, category, rank, notes) VALUES (%s, %s, %s, %s)", (name, category, rank, notes))
            conn.commit()
            conn.close()
            st.success(f"✅ تم إضافة {name}")
        else:
            st.error("❌ الرجاء إدخال الاسم")

# ------------------------------ عرض جميع الأفراد
elif menu == "📋 عرض جميع الأفراد":
    st.subheader("📋 قائمة العسكريين")
    filter_category = st.radio("تصفية:", ["الكل", "سوري", "لبناني"], horizontal=True)
    conn = get_connection()
    if filter_category == "الكل":
        df = pd.read_sql("SELECT * FROM military_personnel ORDER BY id DESC", conn)
    else:
        df = pd.read_sql("SELECT * FROM military_personnel WHERE category = %s ORDER BY id DESC", conn, params=(filter_category,))
    conn.close()
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        st.info(f"📌 الإجمالي: {len(df)}")
    else:
        st.warning("لا توجد بيانات")

# ------------------------------ بحث متقدم
elif menu == "🔍 بحث متقدم":
    st.subheader("🔍 البحث")
    search_name = st.text_input("بحث بالاسم")
    search_category = st.selectbox("الفئة", ["الكل", "سوري", "لبناني"])
    if st.button("🔎 ابحث"):
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM military_personnel WHERE (full_name ILIKE %s OR %s = '') AND (category = %s OR %s = 'الكل')", conn, params=(f"%{search_name}%", search_name, search_category, search_category))
        conn.close()
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            st.success(f"✅ تم العثور على {len(df)} نتيجة")
        else:
            st.warning("❌ لم يتم العثور على نتائج")

# ------------------------------ حذف فرد
elif menu == "🗑️ حذف فرد":
    st.subheader("🗑️ حذف فرد")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, full_name, category FROM military_personnel ORDER BY full_name")
    people = cur.fetchall()
    conn.close()
    if people:
        options = {}
        for p in people:
            options[f"{p[1]} (ID: {p[0]} | {p[2]})"] = p[0]
        selected = st.selectbox("اختر الشخص المراد حذفه", list(options.keys()))
        if st.button("🗑️ تأكيد الحذف"):
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM military_personnel WHERE id = %s", (options[selected],))
            conn.commit()
            conn.close()
            st.success(f"✅ تم حذف {selected.split(' (ID:')[0]} بنجاح")
            st.rerun()
    else:
        st.info("لا يوجد أفراد للحذف")

# ------------------------------ إحصائيات
elif menu == "📊 إحصائيات":
    st.subheader("📊 الإحصائيات")
    conn = get_connection()
    total = pd.read_sql("SELECT COUNT(*) as total FROM military_personnel", conn)["total"][0]
    syrian = pd.read_sql("SELECT COUNT(*) as count FROM military_personnel WHERE category = 'سوري'", conn)["count"][0]
    lebanese = pd.read_sql("SELECT COUNT(*) as count FROM military_personnel WHERE category = 'لبناني'", conn)["count"][0]
    conn.close()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("👥 الإجمالي", total)
    col2.metric("🇸🇾 السوريين", syrian)
    col3.metric("🇱🇧 اللبنانيين", lebanese)
    
    # رسم بياني
    fig, ax = plt.subplots()
    ax.bar(['سوري', 'لبناني'], [syrian, lebanese], color=['#1f77b4', '#ff7f0e'])
    ax.set_ylabel('العدد')
    ax.set_title('توزيع العسكريين حسب الفئة')
    st.pyplot(fig)