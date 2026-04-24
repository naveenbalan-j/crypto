import streamlit as st
import random

def power(base, exponent, modulus):
    result = 1
    base = base % modulus
    while exponent > 0:
        if exponent % 2 == 1:
            result = (result * base) % modulus
        exponent = exponent >> 1
        base = (base * base) % modulus
    return result

def miller_rabin(n, k=5):
    if n <= 1:
        st.write(f"Number {n} is <= 1. Not prime.")
        return False
    if n <= 3:
        st.write(f"Number {n} is a small prime (2 or 3).")
        return True
    if n % 2 == 0:
        st.write(f"Number {n} is even. Composite.")
        return False

    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
    
    st.write(f"Step 0: $n-1 = {n-1} = 2^{r} \\cdot {d}$")

    for i in range(k):
        a = random.randint(2, n - 2)
        st.write(f"--- Iteration {i+1} (Base $a={a}$) ---")
        x = power(a, d, n)
        st.write(f"Computed $x = a^d \\pmod n = {a}^{d} \\pmod {n} = {x}$")
        
        if x == 1 or x == n - 1:
            st.write(f"$x = 1$ or $x = n-1$. Continue to next iteration.")
            continue
        
        for _ in range(r - 1):
            x_prev = x
            x = power(x, 2, n)
            st.write(f"Squaring: $x = x^2 \\pmod n = {x_prev}^2 \\pmod {n} = {x}$")
            if x == n - 1:
                st.write(f"Found $x = n-1$. Continue to next iteration.")
                break
        else:
            st.write(f"None of the conditions met. $n$ is composite.")
            return False
    
    st.write(f"Passed {k} iterations. $n$ is probably prime.")
    return True

def fermat_test(n, k=5):
    if n <= 1:
        st.write(f"Number {n} is <= 1. Not prime.")
        return False
    if n <= 3:
        st.write(f"Number {n} is a small prime (2 or 3).")
        return True
    if n % 2 == 0:
        st.write(f"Number {n} is even. Composite.")
        return False

    st.write(f"Testing primality of $n={n}$ using Fermat's Little Theorem.")
    for i in range(k):
        a = random.randint(2, n - 2)
        res = power(a, n - 1, n)
        st.write(f"Iteration {i+1}: Base $a={a}$, computing $a^{{n-1}} \\pmod n = {a}^{{{n-1}}} \\pmod {n} = {res}$")
        if res != 1:
            st.write(f"Result is not 1. $n$ is composite.")
            return False
        else:
            st.write(f"Result is 1. Continue.")
            
    st.write(f"Passed {k} iterations. $n$ is probably prime.")
    return True

def show_miller():
    st.title("Miller-Rabin Primality Test")

    st.write("Enter a number to check if it's prime.")

    number_input = st.number_input("Enter a number", min_value=0, step=1, format="%d", key="miller_input")

    if st.button("Check Primality"):
        if miller_rabin(int(number_input)):
            st.success(f"{int(number_input)} is probably prime (Miller-Rabin).")
        else:
            st.error(f"{int(number_input)} is composite (Miller-Rabin).")

    if st.button("Back"):
        st.session_state.page = "prime"
        st.rerun()

def show_fermat():
    st.title("Fermat's Primality Test")

    st.write("Enter a number to check if it's prime.")

    number_input = st.number_input("Enter a number", min_value=0, step=1, format="%d", key="fermat_input")

    if st.button("Check Primality"):
        if fermat_test(int(number_input)):
            st.success(f"{int(number_input)} is probably prime (Fermat).")
        else:
            st.error(f"{int(number_input)} is composite (Fermat).")

    if st.button("Back"):
        st.session_state.page = "prime"
        st.rerun()
