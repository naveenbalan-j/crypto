import streamlit as st

def _mini_sha16(message_bytes):
    # Initializes a 16-bit state
    # Processes byte by byte
    state = 0x1234
    
    st.write(f"Initial State: `0x{state:04x}`")
    
    # Padding: append 0x80, then 0x00 to reach multiple of 2, then length
    msg = bytearray(message_bytes)
    msg.append(0x80)
    while (len(msg) + 2) % 4 != 0:
        msg.append(0x00)
    
    length_bits = len(message_bytes) * 8
    msg.extend(length_bits.to_bytes(2, 'big'))
    
    st.write(f"Padded Message (Hex): `{msg.hex()}`")
    
    for i in range(0, len(msg), 2):
        block = int.from_bytes(msg[i:i+2], 'big')
        
        # Simple compression function
        # state = (state rotated left 3) XOR block XOR 0xABCD
        rotated = ((state << 3) & 0xFFFF) | (state >> 13)
        state = rotated ^ block ^ 0xABCD
        
        st.write(f"Block {i//2 + 1}: `0x{block:04x}` -> New State: `0x{state:04x}`")
        
    return state.to_bytes(2, 'big')

def _show_sha_section():
    st.subheader("SHA (Simplified 16-bit Educational Hash)")
    st.caption("A basic hash function resembling SHA's Merkle-Damgård construction algorithm.")
    
    message = st.text_input("Enter Message", "HELLO", key="sha_msg")
    
    if st.button("Compute Hash"):
        msg_bytes = message.encode('utf-8')
        st.write(f"Original Message (Hex): `{msg_bytes.hex()}`")
        
        final_hash = _mini_sha16(msg_bytes)
        st.success(f"Final Hash Output: `0x{final_hash.hex()}`")

def _mini_hmac(key_bytes, msg_bytes):
    # Block size = 4 bytes, Hash output size = 2 bytes
    B = 4
    
    st.write("### HMAC Setup (Key Padding & Formatting)")
    # Key padding / hashing
    if len(key_bytes) > B:
        st.write("Key is longer than block size, hashing key...")
        K = bytearray(_mini_sha16(key_bytes))
    else:
        K = bytearray(key_bytes)
        
    while len(K) < B:
        K.append(0x00)
        
    st.write(f"Formatted Key (Hex): `{K.hex()}`")
    
    ipad = bytearray([0x36] * B)
    opad = bytearray([0x5C] * B)
    
    k_ipad = bytearray([k ^ i for k, i in zip(K, ipad)])
    k_opad = bytearray([k ^ o for k, o in zip(K, opad)])
    
    st.write(f"K ⊕ ipad (Hex): `{k_ipad.hex()}`")
    st.write(f"K ⊕ opad (Hex): `{k_opad.hex()}`")
    
    st.write("### Inner Hash Calculation")
    inner_msg = k_ipad + msg_bytes
    st.write(f"Inner Message (K ⊕ ipad || message) (Hex): `{inner_msg.hex()}`")
    
    inner_hash = _mini_sha16(inner_msg)
    st.write(f"**Inner Hash Result:** `0x{inner_hash.hex()}`")
    
    st.write("### Outer Hash Calculation")
    outer_msg = k_opad + inner_hash
    st.write(f"Outer Message (K ⊕ opad || inner_hash) (Hex): `{outer_msg.hex()}`")
    
    outer_hash = _mini_sha16(outer_msg)
    st.write(f"**Outer Hash Result (Final HMAC):** `0x{outer_hash.hex()}`")
    
    return outer_hash

def _show_hmac_section():
    st.subheader("HMAC (Hash-based Message Authentication Code)")
    st.caption("Constructed using the simplified hash function, following the HMAC standard algorithm.")
    
    key = st.text_input("Enter Secret Key", "SECRET", key="hmac_key")
    message = st.text_input("Enter Message", "HELLO", key="hmac_msg")
    
    if st.button("Compute HMAC"):
        K_bytes = key.encode('utf-8')
        msg_bytes = message.encode('utf-8')
        
        final_mac = _mini_hmac(K_bytes, msg_bytes)
        st.success(f"Final HMAC: `0x{final_mac.hex()}`")

def _block_cipher_encrypt(key_byte, msg_byte):
    # E(k, m) = (m + k) mod 256 ^ 0xA5
    return ((msg_byte + key_byte) % 256) ^ 0xA5

def _mini_cmac(key_bytes, msg_bytes):
    st.write("### CMAC Setup (8-bit Block Size)")
    
    K = key_bytes[0] if len(key_bytes) > 0 else 0x00
    st.write(f"Using Key (First Byte): `0x{K:02x}`")
    
    L = _block_cipher_encrypt(K, 0x00)
    st.write(f"L = E(K, 0x00) = `0x{L:02x}`")
    
    # Subkey generation (Rb = 0x1B)
    K1 = (L << 1)
    if L & 0x80:
        K1 ^= 0x1B
    K1 &= 0xFF
    
    K2 = (K1 << 1)
    if K1 & 0x80:
        K2 ^= 0x1B
    K2 &= 0xFF
    
    st.write(f"Subkey K1: `0x{K1:02x}`")
    st.write(f"Subkey K2: `0x{K2:02x}`")
    
    st.write("### CMAC Computation (CBC-MAC)")
    blocks = [msg_bytes[i:i+1] for i in range(0, len(msg_bytes))]
    
    if len(msg_bytes) == 0:
        blocks = [bytearray([0x80])]
        flag = "padded"
    else:
        flag = "complete"
    
    st.write(f"Message is {flag}.")
    C = 0x00
    st.write(f"Initial MAC C[0] = `0x00`")
    
    for i, b in enumerate(blocks):
        M_i = b[0]
        
        # Last block handling
        if i == len(blocks) - 1:
            if flag == "complete":
                M_i ^= K1
            else:
                M_i ^= K2
            st.write(f"Last Block XORed with Subkey: `0x{M_i:02x}`")
        
        input_blk = C ^ M_i
        C = _block_cipher_encrypt(K, input_blk)
        st.write(f"Block {i+1}: M_i=`0x{b[0]:02x}` -> E(K, `0x{input_blk:02x}`) = C[{i+1}]=`0x{C:02x}`")
        
    return bytes([C])

def _show_cmac_section():
    st.subheader("CMAC (Cipher-based Message Authentication Code)")
    st.caption("Constructed using a Simplified Block Cipher (8-bit state).")
    
    key = st.text_input("Enter Secret Key", "A", key="cmac_key", max_chars=1)
    message = st.text_input("Enter Message", "HELLO", key="cmac_msg")
    
    if st.button("Compute CMAC"):
        if len(key) == 0:
            st.error("Key cannot be empty.")
            return
            
        K_bytes = key.encode('utf-8')
        msg_bytes = message.encode('utf-8')
        
        final_mac = _mini_cmac(K_bytes, msg_bytes)
        st.success(f"Final CMAC: `0x{final_mac.hex()}`")

def show():
    st.title("ex6 - SHA, HMAC, and CMAC")
    st.caption("Custom implementations computing intermediate steps dynamically.")
    
    algorithm = st.radio(
        "Choose algorithm",
        ["SHA", "HMAC", "CMAC"],
        horizontal=True,
        key="ex6_algorithm",
    )
    
    if algorithm == "SHA":
        _show_sha_section()
    elif algorithm == "HMAC":
        _show_hmac_section()
    else:
        _show_cmac_section()

    if st.button("Back", key="ex6_back"):
        st.session_state.page = "home"
        st.rerun()