import streamlit as st

P10 = [3, 5, 2, 7, 4, 10, 1, 9, 8, 6]
P8 = [6, 3, 7, 4, 8, 5, 10, 9]
IP = [2, 6, 3, 1, 4, 8, 5, 7]
EP = [4, 1, 2, 3, 2, 3, 4, 1]
P4 = [2, 4, 3, 1]
IP_INV = [4, 1, 3, 5, 7, 2, 8, 6]

S0 = [
    [1, 0, 3, 2],
    [3, 2, 1, 0],
    [0, 2, 1, 3],
    [3, 1, 0, 2]
]

S1 = [
    [0, 1, 2, 3],
    [2, 0, 1, 3],
    [3, 0, 1, 0],
    [2, 1, 0, 3]
]

def permute(bits, indices):
    return "".join([bits[i-1] for i in indices])

def ls(bits, n):
    return bits[n:] + bits[:n]

def xor(bits1, bits2):
    return "".join(['1' if b1 != b2 else '0' for b1, b2 in zip(bits1, bits2)])

def bin_to_dec(binary):
    return int(binary, 2)

def dec_to_bin(decimal, length=2):
    return format(decimal, f'0{length}b')

def generate_keys(key):
    st.markdown("#### Key Generation")
    key_p10 = permute(key, P10)
    st.write(f"P10({key}) = {key_p10}")
    
    left = key_p10[:5]
    right = key_p10[5:]
    
    # LS 1
    left_ls1 = ls(left, 1)
    right_ls1 = ls(right, 1)
    st.write(f"LS-1 halves: {left_ls1}, {right_ls1}")
    
    k1 = permute(left_ls1 + right_ls1, P8)
    st.markdown(f"**K1:** `{k1}`")
    
    # LS 2 (from LS 1 output)
    left_ls2 = ls(left_ls1, 2)
    right_ls2 = ls(right_ls1, 2)
    st.write(f"LS-2 halves: {left_ls2}, {right_ls2}")
    
    k2 = permute(left_ls2 + right_ls2, P8)
    st.markdown(f"**K2:** `{k2}`")
    
    return k1, k2

def s_box_substitution(bits, sbox):
    row = bin_to_dec(bits[0] + bits[3])
    col = bin_to_dec(bits[1] + bits[2])
    return dec_to_bin(sbox[row][col], 2)

def function_fk(bits, key, round_num):
    st.markdown(f"**Round {round_num} $f_K$**")
    left, right = bits[:4], bits[4:]
    st.write(f"Left: {left}, Right: {right}")
    
    ep = permute(right, EP)
    st.write(f"EP(Right): {ep}")
    
    xored = xor(ep, key)
    st.write(f"EP XOR K{round_num}: {xored}")
    
    s0_input = xored[:4]
    s1_input = xored[4:]
    
    s0_out = s_box_substitution(s0_input, S0)
    s1_out = s_box_substitution(s1_input, S1)
    st.write(f"S0({s0_input}) -> {s0_out}, S1({s1_input}) -> {s1_out}")
    
    s_out = s0_out + s1_out
    p4_out = permute(s_out, P4)
    st.write(f"P4({s_out}) -> {p4_out}")
    
    final = xor(left, p4_out)
    st.write(f"Left XOR P4: {final}")
    
    return final, right

def encrypt_decrypt(text, keys, is_encrypt=True):
    k1, k2 = keys
    if not is_encrypt:
        k1, k2 = k2, k1
    
    st.markdown("#### Initial Permutation")
    initial_perm = permute(text, IP)
    st.write(f"IP({text}) = {initial_perm}")
    
    # Round 1
    left_1, right_1 = function_fk(initial_perm, k1, 1)
    
    # Switch (Swap) before Inverse Initial Permutation
    switched = right_1 + left_1
    st.write(f"Switched (Swap): {switched}")

    st.markdown("#### Inverse Initial Permutation")
    cipher = permute(switched, IP_INV)
    st.write(f"IP^-1({switched}) = {cipher}")
    
    return cipher

def show():
    st.title("Simplified DES (S-DES)")
    
    mode = st.selectbox("Operation", ["Encrypt", "Decrypt"])
    
    key_input = st.text_input("Enter 10-bit Key (e.g., 1010000010)", max_chars=10)
    text_input = st.text_input("Enter 8-bit Text (e.g., 10101010)", max_chars=8)
    
    if st.button("Execute"):
        if len(key_input) != 10 or not all(c in '01' for c in key_input):
            st.error("Key must be exactly 10 bits (0s and 1s).")
            return
        if len(text_input) != 8 or not all(c in '01' for c in text_input):
            st.error("Text must be exactly 8 bits (0s and 1s).")
            return
            
        keys = generate_keys(key_input)
        
        if mode == "Encrypt":
            st.subheader("Encryption Process")
            result = encrypt_decrypt(text_input, keys, is_encrypt=True)
            st.success(f"Ciphertext: {result}")
        else:
            st.subheader("Decryption Process")
            result = encrypt_decrypt(text_input, keys, is_encrypt=False)
            st.success(f"Plaintext: {result}")

    if st.button("Back"):
        st.session_state.page = "ex4_menu"
        st.rerun()
