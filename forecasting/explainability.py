import shap
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

def explain_model(model, X_train: pd.DataFrame):
    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_train)
        fig, ax = plt.subplots(figsize=(8, 4))
        shap.summary_plot(shap_values, X_train, plot_type="bar", show=False)
        st.pyplot(fig)
        plt.close()
    except Exception as e:
        st.warning(f"SHAP explanation unavailable: {e}")