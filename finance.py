import streamlit as st
import hashlib

# Setup the Page
st.set_page_config(page_title="Finance Balancer", layout="centered")
st.title("🔐 Secure Finance Balancer")
st.write("Maintain your lending data with Private IDs and Security Codes.")

# Initialize "Database" in memory
if 'users' not in st.session_state:
    st.session_state.users = {}
if 'ledger' not in st.session_state:
    st.session_state.ledger = []

# --- SIDEBAR: ACCOUNT CREATION ---
st.sidebar.header("Create Account")
new_user = st.sidebar.text_input("Username")
new_code = st.sidebar.text_input("Security Code", type="password")

if st.sidebar.button("Generate Private ID"):
    if new_user and new_code:
        p_id = hashlib.sha256(new_user.encode()).hexdigest()[:8]
        st.session_state.users[p_id] = {"name": new_user, "code": new_code, "balance": 0}
        st.sidebar.success(f"Your ID: {p_id}")
        st.sidebar.info("Save this ID! You need it to transact.")

# --- MAIN INTERFACE: TWO TABS ---
tab1, tab2, tab3 = st.tabs(["Lend Money", "Verify & Borrow", "My Ledger"])

with tab1:
    st.header("Lend Money")
    p_id = st.text_input("Your Private ID (Provider)")
    b_id = st.text_input("Borrower's Private ID")
    amount = st.number_input("Amount", min_value=1)
    p_code = st.text_input("Your Security Code", type="password", key="lender_code")
    
    if st.button("Log Lending Request"):
        if p_id in st.session_state.users and st.session_state.users[p_id]['code'] == p_code:
            tx_id = len(st.session_state.ledger)
            st.session_state.ledger.append({
                "id": tx_id, "provider": p_id, "borrower": b_id, 
                "amount": amount, "status": "PENDING"
            })
            st.success("Request sent! The borrower must now verify it.")
        else:
            st.error("Invalid ID or Code")

with tab2:
    st.header("Verify Borrowed Money")
    my_id = st.text_input("Your ID (Borrower)", key="b_id_verify")
    my_code = st.text_input("Your Security Code", type="password", key="b_code_verify")
    
    pending = [t for t in st.session_state.ledger if t['borrower'] == my_id and t['status'] == "PENDING"]
    
    if pending:
        for tx in pending:
            st.write(f"Transaction ID: {tx['id']} | Amount: ${tx['amount']} from {tx['provider']}")
            if st.button(f"Confirm Debt {tx['id']}"):
                if st.session_state.users[my_id]['code'] == my_code:
                    tx['status'] = "APPROVED"
                    st.session_state.users[tx['provider']]['balance'] += tx['amount']
                    st.session_state.users[my_id]['balance'] -= tx['amount']
                    st.rerun()
    else:
        st.write("No pending transactions for you.")

with tab3:
    st.header("Global Ledger (Encrypted View)")
    # This shows how data looks to the public/admin
    st.table(st.session_state.ledger)