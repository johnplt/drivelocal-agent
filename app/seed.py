import os
import psycopg
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DATABASE_URL = os.getenv("DATABASE_URL")

hf_client = InferenceClient(token=HF_TOKEN)


def get_embedding(text: str) -> list[float]:
    """Génère un embedding vectoriel via le SDK officiel Hugging Face."""
    embedding = hf_client.feature_extraction(text, model=HF_MODEL)

    if hasattr(embedding, "tolist"):
        embedding = embedding.tolist()

    if (
        isinstance(embedding, list)
        and len(embedding) > 0
        and isinstance(embedding[0], list)
    ):
        return embedding[0]

    return embedding


def init_seed():
    if not DATABASE_URL:
        raise ValueError("La variable d'environnement DATABASE_URL est introuvable.")

    print("Connexion à la base PostgreSQL...")
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM modeles_vehicules;")
            (nb_modeles,) = cur.fetchone()

            if nb_modeles > 0:
                print(
                    f"Seed déjà effectué ({nb_modeles} modèles présents). Aucune insertion réalisée."
                )
                return

            print("Insertion des agences...")
            agences = [
                ("DriveLocal Paris Centre", "Paris"),
                ("DriveLocal Lyon Part-Dieu", "Lyon"),
                ("DriveLocal Marseille Gare", "Marseille"),
            ]
            cur.executemany(
                "INSERT INTO agences (nom, ville) VALUES (%s, %s);",
                agences,
            )

            print("Génération des embeddings et insertion des modèles...")
            modeles = [
                {
                    "marque": "Renault",
                    "modele": "Clio 5",
                    "cat": "Citadine",
                    "desc": "Petite voiture économique idéale pour les trajets urbains et se garer facilement en ville.",
                },
                {
                    "marque": "Peugeot",
                    "modele": "3008",
                    "cat": "SUV",
                    "desc": "SUV familial spacieux avec grand coffre, idéal pour les longs trajets et la montagne.",
                },
                {
                    "marque": "Tesla",
                    "modele": "Model 3",
                    "cat": "Berline Électrique",
                    "desc": "Berline 100% électrique moderne avec conduite autonome assistée et grande autonomie.",
                },
                {
                    "marque": "BMW",
                    "modele": "Série 3",
                    "cat": "Berline Premium",
                    "desc": "Berline élégante et sportive, offre un grand confort de route pour rendez-vous professionnels.",
                },
            ]

            for m in modeles:
                emb = get_embedding(m["desc"])
                cur.execute(
                    """
                    INSERT INTO modeles_vehicules (marque, modele, categorie, description, embedding)
                    VALUES (%s, %s, %s, %s, %s::vector);
                    """,
                    (m["marque"], m["modele"], m["cat"], m["desc"], str(emb)),
                )

            print("Insertion des véhicules...")
            vehicules = [
                (1, 1, 35.00, True),
                (2, 1, 75.00, True),
                (3, 1, 95.00, True),
                (4, 1, 110.00, True),
                (1, 2, 38.00, True),
                (2, 2, 70.00, True),
                (3, 3, 90.00, True),
            ]
            cur.executemany(
                """
                INSERT INTO vehicules (modele_id, agence_id, prix_jour_eur, disponible)
                VALUES (%s, %s, %s, %s);
                """,
                vehicules,
            )

            print("Insertion des options...")
            options = [
                ("Siège bébé", 5.00, "Siège adapté de 9 à 36kg"),
                ("Conducteur additionnel", 8.00, "Ajout d'un deuxième conducteur"),
                ("GPS Premium", 4.00, "GPS mis à jour avec info trafic"),
                ("Chaînes neige", 6.00, "Paire de chaînes adaptée au véhicule"),
            ]
            cur.executemany(
                """
                INSERT INTO options_location (nom, prix_jour_eur, description)
                VALUES (%s, %s, %s);
                """,
                options,
            )

        conn.commit()

    print("Base de données initialisée avec succès !")


if __name__ == "__main__":
    init_seed()