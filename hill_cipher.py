import numpy as np
import math
import streamlit as st

def show():
    st.title("Hill Cipher")

    mode = st.selectbox("Enter mode", ["Encrypt", "Decrypt"]).lower()
    text = st.text_input("Enter text")
    key = st.text_input("Enter key")

    if st.button("Execute"):
        if not text or not key:
            st.error("Please enter both text and key.")
            return

        text_case = []
        for ch in text:
            if ch.islower():
                text_case.append("lower")
            else:
                text_case.append("upper")

        text = text.upper()
        key = key.upper()

        key_length = len(key)
        size = int(math.sqrt(key_length))
        
        if size * size != key_length:
            st.error("Key length must be a perfect square.")
            return

        key_numbers = []
        for ch in key:
            key_numbers.append(ord(ch) - 65)

        try:
            key_matrix = np.array(key_numbers).reshape(size, size)
        except Exception as e:
            st.error(f"Error creating key matrix: {e}")
            return
        if mode == "encrypt":
            while len(text) % size != 0:
                text += "X"
                text_case.append("upper")

            text_numbers = []
            for ch in text:
                text_numbers.append(ord(ch) - 65)

            cipher_numbers = []

            for i in range(0, len(text_numbers), size):
                block = text_numbers[i:i+size]
                try:
                    result = np.dot(key_matrix, block) % 26
                except Exception as e:
                    st.error(f"Error in matrix multiplication: {e}")
                    return

                for num in result:
                    cipher_numbers.append(int(num))

            cipher_text = ""
            for i in range(len(cipher_numbers)):
                ch = chr(cipher_numbers[i] + 65)
                if i < len(text_case) and text_case[i] == "lower":
                    ch = ch.lower()
                cipher_text += ch

            st.success(f"Cipher Text: {cipher_text}")

        elif mode == "decrypt":

            try:
                det = int(round(np.linalg.det(key_matrix))) % 26
                det_inv = 0
                for i in range(1, 26):
                    if (det * i) % 26 == 1:
                        det_inv = i
                        break
                
                if det_inv == 0:
                    st.error("Key matrix is not invertible modulo 26. Cannot decrypt.")
                    return

                key_matrix_inv = np.linalg.inv(key_matrix)
                adjoint = np.round(np.linalg.det(key_matrix) * key_matrix_inv).astype(int) 
                                
                det_val = np.linalg.det(key_matrix)
                det_int = int(round(det_val))
                det_mod = det_int % 26
                
                det_inv = 0
                for i in range(1, 26):
                    if (det_mod * i) % 26 == 1:
                        det_inv = i
                        break
                
                if det_inv == 0:
                    st.error("Determinant has no modular inverse. Key is invalid for decryption.")
                    return

                key_matrix_inv_float = np.linalg.inv(key_matrix)
                adjoint = np.round(det_val * key_matrix_inv_float).astype(int)
                
                inverse_key = (det_inv * adjoint) % 26
                
                inverse_key = np.round(inverse_key).astype(int)

                text_numbers = []
                for ch in text:
                    text_numbers.append(ord(ch) - 65)

                plain_numbers = []

                for i in range(0, len(text_numbers), size):
                    block = text_numbers[i:i+size]
                    result = np.dot(inverse_key, block) % 26

                    for num in result:
                        plain_numbers.append(int(num))

                plain_text = ""
                for i in range(len(plain_numbers)):
                    ch = chr(plain_numbers[i] + 65)
                    if i < len(text_case) and text_case[i] == "lower":
                        ch = ch.lower()
                    plain_text += ch

                st.success(f"Plain Text: {plain_text}")

            except Exception as e:
                st.error(f"An error occurred during decryption: {e}")

    if st.button("Back"):
        st.session_state.page = "cipher_menu"
        st.rerun()