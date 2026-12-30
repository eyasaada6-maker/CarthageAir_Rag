
from assistant_carthage_air.modele import llm
from assistant_carthage_air.outils import (
    consulter_mes_vols,
    rechercher_vols
)

# Liste des outils disponibles
outils = [
    consulter_mes_vols,
    rechercher_vols
]

# Dictionnaire pour retrouver un outil par son nom
outils_dict = {
    outil.name: outil
    for outil in outils
}

# Connecter les outils au modèle
modele_avec_outils = llm.bind_tools(outils)


def executer_agent(question):
    """Exécute une question avec appel automatique des outils."""

    messages = [
      (
    "system",
    """
    Tu es l'assistant virtuel officiel de Carthage Air.

    Règles obligatoires :
    - Réponds toujours en français.
    - Utilise les outils pour récupérer les informations sur les vols.
    - N'invente jamais les informations.
    - Les prix sont toujours exprimés en dinars tunisiens (DT).
    - Ne convertis jamais les prix en euros ou dans une autre devise.
    - Présente les vols de manière claire et concise.
    - Indique le numéro du vol, la date, l'heure,
      l'origine, la destination et le statut.
    - Ne dis pas qu'un vol est à l'heure si cette information
      n'est pas confirmée par les données.
    """
),
        ("human", question)
    ]

    # Première réponse du modèle
    reponse = modele_avec_outils.invoke(messages)

    # Exécuter les outils demandés
    while reponse.tool_calls:

        messages.append(reponse)

        for appel in reponse.tool_calls:
            nom_outil = appel["name"]
            arguments = appel["args"]

            print(f"\n[Outil exécuté] : {nom_outil}")

            resultat = outils_dict[nom_outil].invoke(arguments)

            messages.append({
                "role": "tool",
                "tool_call_id": appel["id"],
                "content": str(resultat)
            })

        # Renvoyer les résultats au modèle
        reponse = modele_avec_outils.invoke(messages)

    return reponse.content
