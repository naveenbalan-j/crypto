import streamlit as st
def euclidean(a,b):
    st.write(f"Calculating GCD(a={a}, b={b})")
    if b==0:
        st.write(f"b is 0. GCD is {a}")
        return a
    else:
        st.write(f"{a} = {a//b} * {b} + {a%b}")
        return euclidean(b,a%b)

def show():
    st.title("Euclidean Algorithm for GCD")
    a = abs(st.number_input("Enter first number",min_value=0, step=1, format="%d"))
    b = abs(st.number_input("Enter second number",min_value=0, step=1, format="%d"))
    
    if st.button("Get GCD"):
        if euclidean(a,b):
            res=euclidean(a,b)
            st.success(f"GCD of {int(a)} and {int(b)} is {res}")
        else:
            st.error("Error finding GCD")
            
    if st.button("Back"):
        st.session_state.page = "prime"
        st.rerun()