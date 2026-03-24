import streamlit as st
import numpy as np
from scipy.optimize import linprog
import pandas as pd

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(page_title="Smart Study Planner", page_icon="📚", layout="wide")

# --- 1. ฐานข้อมูลความยากวิชา ---
subject_database = {
    "คณิตศาสตร์": 5.0, "ฟิสิกส์": 4.8, "เคมี": 4.5,
    "ภาษาอังกฤษ": 4.2, "ชีววิทยา": 3.8, "สังคมศึกษา": 3.0, "ภาษาไทย": 2.5
}

# --- 2. ส่วนหัวของเว็บ ---
st.title("📚 Smart Study Planner (AI จัดตารางอัจฉริยะ)")
st.markdown("ระบบคำนวณสัดส่วนเวลาอ่านหนังสือที่คุ้มค่าที่สุดด้วย **Linear Programming (MC#2)**")
st.divider()

# --- 3. แถบตั้งค่าด้านซ้าย (Sidebar) ---
with st.sidebar:
    st.header("⚙️ 1. ตั้งค่าเวลาว่าง")
    hours_per_day = st.number_input("เวลาว่างต่อวัน (ชั่วโมง)", min_value=1, max_value=24, value=3)
    study_days = st.number_input("จำนวนวันที่อ่านต่อสัปดาห์", min_value=1, max_value=7, value=6)
    total_weekly_hours = hours_per_day * study_days
    
    st.success(f"⏳ เวลาว่างรวมของคุณคือ: **{total_weekly_hours} ชั่วโมง/สัปดาห์**")

# --- 4. ส่วนเลือกวิชาและประเมินตัวเอง ---
st.header("🎯 2. เลือกวิชาและระดับความเก่ง")
st.caption("คลิกที่ช่องด้านล่างเพื่อเลือกวิชาที่คุณต้องการจัดตาราง (เลือกกี่วิชาก็ได้จากทั้งหมด 7 วิชา)")

selected_subject_names = st.multiselect(
    "เลือกวิชาที่ต้องสอบ", 
    list(subject_database.keys())
)

user_selected_subjects = []
if selected_subject_names:
    st.markdown("---")
    st.markdown("**ปรับระดับความเก่งของคุณ** (1 = อ่อนมาก ต้องเน้นสุดๆ | 5 = เก่งมาก อ่านแค่ทบทวน)")
    
    cols = st.columns(3) 
    for idx, subj in enumerate(selected_subject_names):
        with cols[idx % 3]: 
            st.markdown(f"**{subj}**")
            skill = st.slider("", 1, 5, 3, key=subj)
            user_selected_subjects.append({"name": subj, "skill_level": skill})

st.write("") 

# --- 5. ปุ่มคำนวณและแสดงผล (สมองกล MC#2) ---
if st.button("✨ ให้ AI จัดตารางให้เลย!", type="primary", use_container_width=True):
    if not user_selected_subjects:
        st.warning("⚠️ กรุณาคลิกเลือกอย่างน้อย 1 วิชาที่ช่องด้านบนครับ")
    else:
        num_subjects = len(user_selected_subjects)
        c, bounds = [], []
        
        for subj in user_selected_subjects:
            base_diff = subject_database[subj["name"]]
            dynamic_weight = base_diff * (6 - subj["skill_level"])
            c.append(-dynamic_weight) 
            
            # ขอบเขต: อ่านขั้นต่ำ 1 ชม. และไม่เกิน 40% ของเวลารวม
            bounds.append((1.0, total_weekly_hours * 0.40)) 
            
        A_ub = np.array([[1] * num_subjects])
        b_ub = np.array([total_weekly_hours])

        # แก้สมการ Linear Programming
        result = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method='highs')

        st.divider() 
        
        if result.success:
            st.subheader("🎉 ตารางอ่านหนังสือที่เหมาะสมที่สุดสำหรับคุณ")
            
            results_data = []
            total_used = 0
            for i, subj in enumerate(user_selected_subjects):
                hours = result.x[i]
                total_used += hours
                results_data.append({
                    "📚 วิชา": subj["name"],
                    "⭐ ความเก่ง": "⭐" * subj["skill_level"],
                    "⏱️ ชม. / สัปดาห์": f"{hours:.1f}",
                    "📅 เฉลี่ย ชม. / วัน": f"{hours / study_days:.1f}"
                })
                
            df = pd.DataFrame(results_data)
            
            # แสดงตาราง
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.info(f"✅ AI ได้จัดสรรเวลาให้คุณครบถ้วน: **{total_used:.1f} / {total_weekly_hours} ชั่วโมง**")
        else:
            st.error("❌ ไม่สามารถจัดตารางได้ กรุณาลองเพิ่มเวลาว่าง หรือลดจำนวนวิชาลงครับ")