import streamlit as st

def show():
    st.title("Playfair Cipher")

    mode = st.selectbox("Choose mode", ["Encrypt", "Decrypt"])
    key = st.text_input("Enter key")
    text = st.text_input("Enter text")

    if st.button("Execute"):
        result = playfair_cipher(text, key, mode)
        st.success(f"Result: {result}")

    if st.button("Back"):
        st.session_state.page = "home"
        st.rerun()

def prepare_input(text):
    text = "".join([c for c in text if c.isalpha()])
    return text

def generate_table(key):
    key = prepare_input(key)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    table = []
    
    for char in key:
        if char not in table:
            table.append(char)
            
    for char in alphabet:
        if char not in table:
            table.append(char)
    
    return [table[i:i+13] for i in range(0, 52, 13)]

def find_position(table, char):
    for r in range(4):
        for c in range(13):
            if table[r][c] == char:
                return r, c
    return None

def playfair_cipher(text, key, mode):
    table = generate_table(key)
    text = prepare_input(text)
    
    if mode == "Encrypt":
        processed_text = ""
        i = 0
        while i < len(text):
            a = text[i]
            if i + 1 < len(text):
                b = text[i+1]
                if a == b:
                    processed_text += a + "X"
                    i += 1
                else:
                    processed_text += a + b
                    i += 2
            else:
                processed_text += a + "X"
                i += 1
        text = processed_text
    
    result = ""
    shift = 1 if mode == "Encrypt" else -1
    
    for i in range(0, len(text), 2):
        r1, c1 = find_position(table, text[i]) # type: ignore
        r2, c2 = find_position(table, text[i+1]) # type: ignore
        
        if r1 is None or r2 is None:
            continue

        if r1 == r2: 
            result += table[r1][(c1 + shift) % 13]
            result += table[r2][(c2 + shift) % 13]
        elif c1 == c2: 
            result += table[(r1 + shift) % 4][c1]
            result += table[(r2 + shift) % 4][c2]
        else:
            result += table[r1][c2]
            result += table[r2][c1]
            
    return result
