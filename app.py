import streamlit as st

if "page" not in st.session_state:
    st.session_state.page = "home"

st.title("Cryptography Experiments")

if st.session_state.page == "home":
    if st.button("ex1"):
        st.session_state.page = "cipher_menu"
        st.rerun()
    if st.button("ex2"):
        st.session_state.page = "playfair"
        st.rerun()
    if st.button("ex3"):
        st.session_state.page = "prime"
        st.rerun()
    if st.button("ex4"):
        st.session_state.page = "ex4_menu"
        st.rerun()
    if st.button("ex5"):
        st.session_state.page = "ex5"
        st.rerun()
    if st.button("ex6"):
        st.session_state.page = "ex6"
        st.rerun()

elif st.session_state.page == "cipher_menu":
    st.subheader("Choose Cipher")

    if st.button("Shift Cipher"):
        st.session_state.page = "shift"
        st.rerun()

    if st.button("Hill Cipher"):
        st.session_state.page = "hill"
        st.rerun()

elif st.session_state.page == "shift":
    import shift_cipher
    shift_cipher.show()

elif st.session_state.page == "hill":
    import hill_cipher
    hill_cipher.show()

elif st.session_state.page == "playfair":
    import playfair_cipher
    playfair_cipher.show()

elif st.session_state.page == "prime":
    st.subheader("Choose any one")
    
    if st.button("Miller-rabin primality test"):
        st.session_state.page="miller-rabin"
        st.rerun()
    if st.button("Fermat's Primality Test"):
        st.session_state.page="fermat"
        st.rerun()
    if st.button("Euclidean Algorithm"):
        st.session_state.page="euclidean"
        st.rerun()

    if st.button("Back"):
        st.session_state.page = "home"
        st.rerun()

elif st.session_state.page == "miller-rabin":
    import prime
    prime.show_miller()

elif st.session_state.page == "fermat":
    import prime
    prime.show_fermat()

elif st.session_state.page == "euclidean":
    import Eucledian
    Eucledian.show()

elif st.session_state.page == "ex4_menu":
    st.subheader("Choose Encryption Standard")

    if st.button("Single DES (S-DES)"):
        st.session_state.page = "des"
        st.rerun()

    if st.button("Advanced Encryption Standard (AES)"):
        st.session_state.page = "aes"
        st.rerun()

    if st.button("Back"):
        st.session_state.page = "home"
        st.rerun()

elif st.session_state.page == "des":
    import des_cipher
    des_cipher.show()

elif st.session_state.page == "aes":
    import aes_cipher
    aes_cipher.show()

elif st.session_state.page == "ex5":
    import ex5
    ex5.show()

elif st.session_state.page == "ex6":
    import ex6
    ex6.show()