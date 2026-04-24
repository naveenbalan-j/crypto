import streamlit as st

def show():
    st.title("Shift Cipher")

    mode = st.selectbox("Choose mode", ["Encrypt", "Decrypt"])
    text = st.text_input("Enter text")
    key = st.number_input("Enter key", min_value=0, max_value=25)

    if st.button("Execute"):
        result = ""
        effective_key = key if mode == "Encrypt" else -key
        
        for char in text:
            if char.isalpha():
                shift = ord('A') if char.isupper() else ord('a')
                result += chr((ord(char) - shift + effective_key) % 26 + shift)
            else:
                result += char

        st.success(f"Result: {result}")

    if st.button("Back"):
        st.session_state.page = "cipher_menu"
        st.rerun()