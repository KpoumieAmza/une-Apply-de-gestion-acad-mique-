import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import plotly.express as px
import io
from streamlit_lottie import st_lottie
import requests


class LogistiqueFromScratch:
    def __init__(self, lr=0.01, n_iters=2000):
        self.lr = lr
        self.n_iters = n_iters
        self.weights = None
        self.bias = 0
        self.losses = []

    def sigmoid(self, z):
        return 1 / (1 + np.exp(-z))

    def fit(self, X, y):
        n_samples, n_features = X.shape
        self.weights = np.zeros((n_features, 1))

        for i in range(self.n_iters):
            linear = np.dot(X, self.weights) + self.bias
            y_pred = self.sigmoid(linear)

            # Log-loss
            loss = -np.mean(
                y * np.log(y_pred + 1e-9) +
                (1 - y) * np.log(1 - y_pred + 1e-9)
            )
            self.losses.append(loss)

            dw = (1 / n_samples) * np.dot(X.T, (y_pred - y))
            db = (1 / n_samples) * np.sum(y_pred - y)

            self.weights -= self.lr * dw
            self.bias -= self.lr * db

    def predict(self, X):
        linear = np.dot(X, self.weights) + self.bias
        y_pred = self.sigmoid(linear)
        return (y_pred >= 0.5).astype(int)

    def predict_proba(self, X):
        linear = np.dot(X, self.weights) + self.bias
        return self.sigmoid(linear)


def main():
    def calcul_taux_na(df: pd.DataFrame) -> pd.Series:
        # Calcule le taux de valeurs manquantes par colonne
        return df.isna().sum()

    def nettoyer_colonne(df: pd.DataFrame, col: str, seuil: float) -> tuple:
        """
        Nettoie une colonne selon la règle :
        - NA < seuil : suppression des lignes NA
        - NA >= seuil : imputation (moyenne ou mode)
        Retourne le DataFrame nettoyé et l'action effectuée
        """

        taux_na = df[col].isna().mean()

        if taux_na < seuil:
            lignes_avant = len(df)
            df = df[df[col].notna()]
            lignes_supprimer = lignes_avant-len(df)
            action = f"Suppression de {lignes_supprimer} lignes"
        else:
            if pd.api.types.is_numeric_dtype(df[col]):
                valeur = round(df[col].mean(), 2)
                df[col].fillna(valeur, inplace=True)
                action = f"Remplacement par la moyenne ({valeur})"
            else:
                valeur = df[col].mode()[0]
                df[col].fillna(valeur, inplace=True)
                action = f"Remplacement par le mode ({valeur})"
        return df, round(taux_na * 100, 2), action

    def nettoyer_dataframe(df: pd.DataFrame, seuil: float) -> tuple:
        """
        Applique le nettoyage à tout le DataFrame
        Retourne :
        - DataFrame nettoyé
        - Rapport de nettoyage
        """

        df_clean = df.copy()
        rapport = []
        df_clean.drop_duplicates(inplace=True)
    
        for col in df_clean.columns:
            df_clean, taux_na, action = nettoyer_colonne(df_clean, col, seuil)
            rapport.append({
                "Colonne": col,
                "Taux NA (%)": taux_na,
                "Action": action
            })
        return df_clean, pd.DataFrame(rapport)

    # importation des donnees
    # df = pd.read_csv("donnees_academiques_synthetiques.csv")

    st.set_page_config(page_title="SmartENSPD", layout="wide", page_icon="🎓")
    st.image("./imgLog/log.png", width=150)
    st.title("SmartENSPD – Système Intelligent de Gestion Académique")

    fichier = st.file_uploader("Choisissez un fichier ", type=["csv", "xlsx"])

    if fichier is not None:
        nom_fichier = fichier.name
        extension = nom_fichier.split('.')[-1].lower()
        if extension == 'csv':
            df = pd.read_csv(fichier)
            st.write("fichier CSV charge")
            st.dataframe(df.head(10))
            # fonction de nettoyage de donnee
            st.subheader("🧹 Nettoyage des données")
            df_clean = df.copy()
            seuil = st.slider("Seuil maximum de valeurs manquantes (%)", 10, 90, 50, step=5) / 100
            if st.button("🚀Lancer le nettoyage"):
                lignes_avant = len(df_clean)
                donnee_clean, rapport = nettoyer_dataframe(df_clean, seuil)
                lignes_apres = len(donnee_clean)
                st.success("Nettoyage terminé")
                col1, col2, col3 = st.columns(3)
                col1.metric("Lignes avant", lignes_avant)
                col2.metric("Lignes après", lignes_apres)
                col3.metric("Lignes supprimées", lignes_avant - lignes_apres)        
                st.subheader("📋 Rapport de nettoyage")
                st.dataframe(rapport)
                st.subheader("📊 Données nettoyées")
                st.dataframe(donnee_clean.head())
                csv = df_clean.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "📥 Télécharger le fichier nettoyé",
                    csv,
                    "donnees_nettoyees.csv",
                    "text/csv"
                )

        elif extension in ["xlsx", "xls"]:
            df = pd.read_excel(fichier)
            st.write("Fichier Excel chargé :")
            st.dataframe(df.head(10))
            # fonction de nettoyage de donnee
            st.subheader("🧹 Nettoyage des données")
            df_clean = df.copy()
            seuil = st.slider("Seuil maximum de valeurs manquantes (%)", 10, 90, 50, step=5) / 100
            if st.button("🚀Lancer le nettoyage"):
                lignes_avant = len(df_clean)
                donnee_clean, rapport = nettoyer_dataframe(df_clean, seuil)
                lignes_apres = len(donnee_clean)
                st.success("Nettoyage terminé") 
                col1, col2, col3 = st.columns(3)
                col1.metric("Lignes avant", lignes_avant)
                col2.metric("Lignes après", lignes_apres)
                col3.metric("Lignes supprimées", lignes_avant - lignes_apres)
                st.subheader("📋 Rapport de nettoyage")
                st.dataframe(rapport)
                st.subheader("📊 Données nettoyées")
                st.dataframe(donnee_clean.head())
                buffer = io.BytesIO()
                df_clean.to_excel(buffer, index=False, engine="xlsxwriter")
                buffer.seek(0)

                st.download_button(
                    label="📥 Télécharger le fichier nettoyé",
                    data=buffer.getvalue(),
                    file_name="donnees_nettoyees.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

        else:
            st.error("Type de fichier non supporté ! Veuillez charger un CSV ou Excel.")
# on commence l'analyse statisque des performance academyque
    st.subheader("Analyse statistique des performance academique")
    if st.button("Lancer l'analyse"):
        st.success("L'analyse terminé")
        st.write(df_clean.describe())
        st.subheader("Réussite et échec par niveau d'étude")
# Réussite et échec par niveau d'étude
        df_filier = (df_clean.groupby(["filiere", "reussite"]).size().unstack(fill_value=0))
        fig, ax = plt.subplots(figsize=(10, 6))
        df_filier.plot(kind="bar", stacked=True, ax=ax)
        ax.set_ylabel("Effective")
        ax.set_xlabel("Filiere")
        ax.set_title("Réussite / Échec par filière")
        plt.xticks(rotation=45)
        st.pyplot(fig, use_container_width=False)

# 2. Réussite / Échec par niveau
        st.subheader("Réussite et échec par niveau d'étude")
        df_niveau = (df_clean.groupby(["niveau", "reussite"]).size().unstack(fill_value=0))
        fig, ax = plt.subplots(figsize=(10, 6))
        df_niveau.plot(kind="bar", stacked=True, ax=ax)
        ax.set_ylabel("Effectif")
        ax.set_xlabel("Niveau")
        ax.set_title("Réussite / Échec par niveau")
        st.pyplot(fig, use_container_width=False)
# 3  Note moyenne selon la réussite
        st.subheader("Note moyenne selon la réussite")
        fig, ax = plt.subplots(figsize=(10, 6))
        df_clean.boxplot(column="note_moyenne", by="reussite", ax=ax)
        ax.set_title("Note moyenne selon la réussite")
        ax.set_xlabel("Réussite (0 = Échec, 1 = Réussite)")
        ax.set_ylabel("Note moyenne")
        plt.suptitle("")
        st.pyplot(fig, use_container_width=False)
# 4 Note moyenne vs taux de présence
        st.subheader("Relation entre note moyenne et taux de présence")
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.scatter(df_clean["note_moyenne"], df_clean["taux_presence"])
        ax.set_xlabel("Note moyenne")
        ax.set_ylabel("Taux de présence")
        ax.set_title("Note moyenne vs taux de présence")
        st.pyplot(fig, use_container_width=False)
# 5    Impact des projets
        st.subheader("Impact de la participation aux projets")
        df_proojet = (df_clean.groupby(["participation_projets", "reussite"]).size().unstack(fill_value=0))
        df_proojet.plot(kind="bar", stacked=True, ax=ax)
        ax.set_xlabel("Participation aux projets")
        ax.set_ylabel("Effectif")
        ax.set_title("Réussite selon la participation aux projets")
        st.pyplot(fig, use_container_width=False)

# 6 taux de reussit par filier
        st.subheader("Taux de réussite par filière (%)")
        taux_filier = df_clean.groupby(["filiere"])["reussite"].mean()*100
        fig, ax = plt.subplots(figsize=(10, 6))
        taux_filier.plot(kind="bar", ax=ax)
        ax.set_ylabel("Taux de réussite (%)")
        ax.set_title("Taux de réussite par filière")
        plt.xticks(rotation=45)
        st.pyplot(fig, use_container_width=False)
     

# on commence avec le model de prediction
    if st.button("🚀 Lancer la préparation des données"):

        # Colonnes utilisées par le modèle (ORDRE FIXE)

        feature_cols = [
            "note_moyenne",
            "taux_presence",
            "participation_projets",
            "age"
        ]
        # Mélange des données avant le split
        df_clean = df_clean.sample(frac=1, random_state=42).reset_index(drop=True)

        X = df_clean[feature_cols].values
        y = df_clean["reussite"].values.reshape(-1, 1)
        
        indices = np.random.permutation(len(X))
        X = X[indices]
        y = y[indices]

        # Split AVANT normalisation
        split = int(0.8 * len(X))
        X_train = X[:split]
        X_test = X[split:]
        Y_train = y[:split]
        Y_test = y[split:]

        # Normalisation basée UNIQUEMENT sur le train
        X_mean = X_train.mean(axis=0)
        X_std = X_train.std(axis=0)

        X_train = (X_train - X_mean) / X_std
        X_test = (X_test - X_mean) / X_std

        # Stockage
        st.session_state["X_train"] = X_train
        st.session_state["X_test"] = X_test
        st.session_state["Y_train"] = Y_train
        st.session_state["Y_test"] = Y_test
        st.session_state["X_mean"] = X_mean
        st.session_state["X_std"] = X_std
        st.session_state["feature_cols"] = feature_cols

        st.success("✅ Données prêtes correctement")

    if st.button("📊 Entraîner le modèle"):
        if "X_train" not in st.session_state:
            st.error("Veuillez d'abord préparer les données.")
        else:
            model = LogistiqueFromScratch(lr=0.01, n_iters=2000)
            model.fit(
                st.session_state["X_train"],
                st.session_state["Y_train"]
            )
       
        # Affichage propre des poids
        st.subheader("💡 Importance des variables")
        weights = model.weights.flatten()
        cols = st.session_state["feature_cols"]
        
        importance_df = pd.DataFrame({
            "Variable": cols,
            "Poids (Coefficient)": weights
        }).sort_values(by="Poids (Coefficient)", ascending=False)
        
        st.table(importance_df)
        # Prédictions
        y_train_pred = model.predict(st.session_state["X_train"])
        y_test_pred = model.predict(st.session_state["X_test"])

        # Accuracy
        acc_train = np.mean(
            y_train_pred == st.session_state["Y_train"]
        )
        acc_test = np.mean(
            y_test_pred == st.session_state["Y_test"]
        )

        st.subheader("🎯 Scores du modèle")
        col1, col2 = st.columns(2)
        col1.metric("Accuracy (Train)", f"{acc_train:.2%}")
        col2.metric("Accuracy (Test)", f"{acc_test:.2%}")

        # Matrice de confusion (test)
        st.subheader("📊 Matrice de confusion (Test)")
        cm = np.zeros((2, 2), dtype=int)
        for yt, yp in zip(st.session_state["Y_test"], y_test_pred):
            cm[int(yt)][int(yp)] += 1

        st.dataframe(
            pd.DataFrame(
                cm,
                index=["Réel 0", "Réel 1"],
                columns=["Prédit 0", "Prédit 1"]
            )
        )

        # Courbe de loss
        st.subheader("📉 Évolution de la fonction de coût")
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.plot(model.losses)
        ax.set_xlabel("Itérations")
        ax.set_ylabel("Log-Loss")
        ax.set_title("Courbe d'apprentissage")
        st.pyplot(fig)

        st.session_state['model'] = model

    st.subheader("🔮 Prédiction pour un étudiant")

    if "model" not in st.session_state:
        st.warning("Veuillez d'abord entraîner le modèle.")
    else:
        with st.form("formulair"):
            note = st.number_input("Note moyenne", 0.0, 20.0, 12.0)
            presence = st.number_input("Taux de présence (%)", 0.0, 100.0, 80.0)
            projets = st.number_input("Participation aux projets", 0, 10, 1)
            age = st.number_input("Âge", 14, 30, 20)

            submit = st.form_submit_button("Prédire")

        if submit:
            X_user = np.array([[
                note,
                presence,
                projets,
                age
            ]])

            # NORMALISATION IDENTIQUE AU TRAIN
            X_user = (X_user - st.session_state["X_mean"]) / st.session_state["X_std"]

            model = st.session_state["model"]
            proba = model.predict_proba(X_user)[0][0]
            prediction = int(proba >= 0.5)

            st.subheader("📊 Résultat de la prédiction")
            if prediction == 1:
                st.success(f"✅ Réussite probable ({proba:.2%})")
                st.balloons()  # Petite animation de fête
                st.write("""
                **Félicitations !** Tes efforts portent leurs fruits. D'après tes indicateurs, 
                tu es sur la bonne voie. Continue de maintenir cette rigueur !
                """)
            else:
                st.error(f"❌ Échec probable ({1 - proba:.2%})")
                # st_lottie(lottie_warning, height=200, key="fail")
                st.snow()
                st.image("https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExNHJueGZ3bmZ3bmZ3/3o7abKhOpu0NPGHXYc/giphy.gif", width=100)
                st.info("""
                **Gardez la motivation !** Ce résultat est un indicateur basé sur tes données actuelles. 
                Il te reste du temps pour inverser la tendance, notamment en boostant ta 
                **participation aux projets** ou ta **présence**. Rien n'est figé !
                """)

        
if __name__ == '__main__':
    main()
