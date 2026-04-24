import math
import random
import streamlit as st


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def _extended_gcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = _extended_gcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return g, x, y


def _mod_inverse(a, m):
    g, x, _ = _extended_gcd(a, m)
    if g != 1:
        return None
    return x % m


def _is_prime(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    limit = int(math.isqrt(n))
    for i in range(3, limit + 1, 2):
        if n % i == 0:
            return False
    return True


def _prime_factors(n):
    factors = set()
    while n % 2 == 0:
        factors.add(2)
        n //= 2
    f = 3
    while f * f <= n:
        while n % f == 0:
            factors.add(f)
            n //= f
        f += 2
    if n > 1:
        factors.add(n)
    return factors


def _is_primitive_root(g, p):
    if p <= 2:
        return g == 1
    phi = p - 1
    for q in _prime_factors(phi):
        if pow(g, phi // q, p) == 1:
            return False
    return True


def _generate_small_prime(start=100, end=500):
    primes = [n for n in range(start, end + 1) if _is_prime(n)]
    return random.choice(primes) if primes else None


def _rsa_generate_keys(p, q, e):
    if not _is_prime(p) or not _is_prime(q):
        raise ValueError("p and q must both be prime numbers.")
    if p == q:
        raise ValueError("p and q must be different primes.")

    n = p * q
    phi = (p - 1) * (q - 1)

    if e <= 1 or e >= phi:
        raise ValueError("e must satisfy 1 < e < phi(n).")
    if _gcd(e, phi) != 1:
        raise ValueError("e must be coprime with phi(n).")

    d = _mod_inverse(e, phi)
    if d is None:
        raise ValueError("Could not compute modular inverse for d.")

    return {
        "n": n,
        "phi": phi,
        "e": e,
        "d": d,
        "public_key": (e, n),
        "private_key": (d, n),
    }


def _rsa_encrypt_text(plaintext, e, n):
    cipher_blocks = [pow(ord(ch), e, n) for ch in plaintext]
    return cipher_blocks


def _rsa_decrypt_text(cipher_blocks, d, n):
    chars = [chr(pow(block, d, n)) for block in cipher_blocks]
    return "".join(chars)


def _show_rsa_section():
    st.subheader("RSA")
    st.caption("Key generation, encryption, and decryption.")

    with st.expander("Auto-fill sample prime values"):
        if st.button("Generate Sample p, q, e", key="rsa_generate_sample"):
            p = _generate_small_prime(101, 199)
            q = _generate_small_prime(211, 359)
            while q == p:
                q = _generate_small_prime(211, 359)
            phi = (p - 1) * (q - 1) # type: ignore

            # Choose the first common classroom-friendly e that is valid.
            for candidate in (3, 5, 17, 257, 65537):
                if 1 < candidate < phi and _gcd(candidate, phi) == 1:
                    st.session_state.rsa_p = p
                    st.session_state.rsa_q = q
                    st.session_state.rsa_e = candidate
                    break
            st.rerun()

    p = st.number_input(
        "Prime p",
        min_value=2,
        value=int(st.session_state.get("rsa_p", 61)),
        step=1,
        format="%d",
        key="rsa_p",
    )
    q = st.number_input(
        "Prime q",
        min_value=2,
        value=int(st.session_state.get("rsa_q", 53)),
        step=1,
        format="%d",
        key="rsa_q",
    )
    e = st.number_input(
        "Public exponent e",
        min_value=2,
        value=int(st.session_state.get("rsa_e", 17)),
        step=1,
        format="%d",
        key="rsa_e",
    )

    if st.button("Generate RSA Keys", key="rsa_generate_keys"):
        try:
            rsa_data = _rsa_generate_keys(int(p), int(q), int(e))
            st.session_state.rsa_data = rsa_data
            st.success("RSA keys generated successfully.")
        except ValueError as err:
            st.error(str(err))

    rsa_data = st.session_state.get("rsa_data")
    if rsa_data:
        st.markdown("### RSA Parameters")
        st.write(f"n = p * q = {rsa_data['n']}")
        st.write(f"phi(n) = (p-1)(q-1) = {rsa_data['phi']}")
        st.write(f"Public key (e, n) = ({rsa_data['e']}, {rsa_data['n']})")
        st.write(f"Private key (d, n) = ({rsa_data['d']}, {rsa_data['n']})")

        plaintext = st.text_input(
            "Plaintext (ASCII)",
            value=st.session_state.get("rsa_plaintext", "HELLO"),
            key="rsa_plaintext",
        )

        if st.button("Encrypt with Public Key", key="rsa_encrypt"):
            if not plaintext:
                st.error("Please enter plaintext.")
            elif any(ord(ch) >= rsa_data["n"] for ch in plaintext):
                st.error("Each character code must be smaller than n. Use larger primes.")
            else:
                cipher = _rsa_encrypt_text(plaintext, rsa_data["e"], rsa_data["n"])
                st.session_state.rsa_cipher = cipher
                st.success("Encryption successful.")

        cipher = st.session_state.get("rsa_cipher")
        if cipher:
            st.write("Cipher blocks:")
            st.code(" ".join(str(x) for x in cipher))

            if st.button("Decrypt with Private Key", key="rsa_decrypt"):
                recovered = _rsa_decrypt_text(cipher, rsa_data["d"], rsa_data["n"])
                st.success(f"Recovered plaintext: {recovered}")


def _show_diffie_hellman_section():
    st.subheader("Diffie-Hellman Key Exchange")
    st.caption("Compute shared secret from public parameters and private keys.")

    p = st.number_input(
        "Prime modulus p",
        min_value=3,
        value=int(st.session_state.get("dh_p", 23)),
        step=1,
        format="%d",
        key="dh_p",
    )
    g = st.number_input(
        "Generator g",
        min_value=2,
        value=int(st.session_state.get("dh_g", 5)),
        step=1,
        format="%d",
        key="dh_g",
    )
    a = st.number_input(
        "Alice private key a",
        min_value=1,
        value=int(st.session_state.get("dh_a", 6)),
        step=1,
        format="%d",
        key="dh_a",
    )
    b = st.number_input(
        "Bob private key b",
        min_value=1,
        value=int(st.session_state.get("dh_b", 15)),
        step=1,
        format="%d",
        key="dh_b",
    )

    if st.button("Compute Shared Secret", key="dh_compute"):
        p = int(p)
        g = int(g)
        a = int(a)
        b = int(b)

        if not _is_prime(p):
            st.error("p must be prime.")
            return
        if not 1 < g < p:
            st.error("g must satisfy 1 < g < p.")
            return

        if not _is_primitive_root(g, p):
            st.warning("g is not a primitive root modulo p. Exchange still computes but may be weaker.")

        alice_public = pow(g, a, p)
        bob_public = pow(g, b, p)

        alice_secret = pow(bob_public, a, p)
        bob_secret = pow(alice_public, b, p)

        st.markdown("### Diffie-Hellman Steps")
        st.write(f"Alice public value A = g^a mod p = {alice_public}")
        st.write(f"Bob public value B = g^b mod p = {bob_public}")
        st.write(f"Alice computes K = B^a mod p = {alice_secret}")
        st.write(f"Bob computes K = A^b mod p = {bob_secret}")

        if alice_secret == bob_secret:
            st.success(f"Shared secret established: K = {alice_secret}")
        else:
            st.error("Shared secrets do not match. Please verify inputs.")


def show():
    st.title("ex5 - RSA and Diffie-Hellman")

    algorithm = st.radio(
        "Choose algorithm",
        ["RSA", "Diffie-Hellman"],
        horizontal=True,
        key="ex5_algorithm",
    )

    if algorithm == "RSA":
        _show_rsa_section()
    else:
        _show_diffie_hellman_section()

    if st.button("Back", key="ex5_back"):
        st.session_state.page = "home"
        st.rerun()