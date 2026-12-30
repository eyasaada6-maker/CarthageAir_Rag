
import requests
from datetime import date as date_actuelle, datetime
from geopy.geocoders import Nominatim
from langchain_core.tools import tool


@tool
def consulter_meteo(
    ville: str,
    date: str,
    heure_arrivee: str = None
) -> str:
    """
    Consulte la météo d'une ville à une date donnée.

    Si une heure d'arrivée est fournie, consulte la météo
    à l'heure correspondant au vol.

    Si aucune heure n'est fournie, consulte la météo
    à une heure de référence de 12:00.

    Utilise les données historiques pour une date passée
    et les prévisions pour une date future (maximum 15 jours).
    """

    try:
        # 1. Vérifier la date
        try:
            date_vol = datetime.strptime(date, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return "Format de date invalide. Utilisez YYYY-MM-DD."

        # 2. Déterminer l'heure de consultation
        if heure_arrivee:
            try:
                heure_vol = datetime.strptime(
                    heure_arrivee, "%H:%M"
                ).time()
            except (ValueError, TypeError):
                return "Format d'heure invalide. Utilisez HH:MM."

            mode_consultation = "heure d'arrivée du vol"
            heure_reference = heure_arrivee

        else:
            heure_vol = datetime.strptime("12:00", "%H:%M").time()
            mode_consultation = "heure de référence (12:00)"
            heure_reference = "12:00"

        aujourd_hui = date_actuelle.today()

        # 3. Choisir l'API selon la date
        if date_vol < aujourd_hui:
            url = "https://archive-api.open-meteo.com/v1/archive"
            type_donnees = "historiques"

            champs_horaires = [
                "temperature_2m",
                "precipitation",
                "wind_speed_10m",
                "weather_code"
            ]

        else:
            jours_restants = (date_vol - aujourd_hui).days

            if jours_restants > 15:
                return (
                    "Les prévisions météo sont disponibles uniquement "
                    "pour les 15 prochains jours."
                )

            url = "https://api.open-meteo.com/v1/forecast"
            type_donnees = "prévisionnelles"

            champs_horaires = [
                "temperature_2m",
                "precipitation_probability",
                "wind_speed_10m",
                "weather_code"
            ]

        # 4. Géolocaliser la ville
        geolocator = Nominatim(
            user_agent="carthage_air_assistant"
        )

        localisation = geolocator.geocode(ville, timeout=10)

        if not localisation:
            return f"Impossible de localiser la ville : {ville}."

        # 5. Préparer la requête météo
        params = {
            "latitude": localisation.latitude,
            "longitude": localisation.longitude,
            "hourly": ",".join(champs_horaires),
            "start_date": date,
            "end_date": date,
            "timezone": "auto"
        }

        reponse = requests.get(url, params=params, timeout=20)
        reponse.raise_for_status()

        donnees = reponse.json()
        horaires = donnees.get("hourly", {})

        heures = horaires.get("time", [])

        if not heures:
            return "Aucune donnée météo disponible pour cette date."

        # 6. Trouver l'heure la plus proche
        heure_cible = datetime.combine(date_vol, heure_vol)

        index_proche = min(
            range(len(heures)),
            key=lambda i: abs(
                datetime.fromisoformat(heures[i]) - heure_cible
            )
        )

        heure_trouvee = heures[index_proche]

        temperature = horaires["temperature_2m"][index_proche]
        vent = horaires["wind_speed_10m"][index_proche]
        code_meteo = horaires["weather_code"][index_proche]

        # 7. Traduire le code météo
        descriptions = {
            0: "Ciel dégagé",
            1: "Principalement dégagé",
            2: "Partiellement nuageux",
            3: "Couvert",
            45: "Brouillard",
            48: "Brouillard givrant",
            51: "Bruine légère",
            53: "Bruine modérée",
            55: "Bruine forte",
            61: "Pluie faible",
            63: "Pluie modérée",
            65: "Pluie forte",
            71: "Neige faible",
            73: "Neige modérée",
            75: "Neige forte",
            80: "Averses faibles",
            81: "Averses modérées",
            82: "Averses fortes",
            95: "Orage",
            96: "Orage avec grêle légère",
            99: "Orage avec forte grêle"
        }

        description = descriptions.get(
            code_meteo,
            "Conditions météorologiques inconnues"
        )

        # 8. Construire le résultat
        resultat = (
            f"Météo à {ville} le {date} :\n"
            f"Type de données : {type_donnees}\n"
            f"Mode de consultation : {mode_consultation}\n"
            f"Heure de mesure : {heure_trouvee[11:16]}\n"
            f"Conditions : {description}\n"
            f"Température : {temperature} °C\n"
            f"Vent : {vent} km/h\n"
        )

        if type_donnees == "prévisionnelles":
            probabilite = horaires[
                "precipitation_probability"
            ][index_proche]

            resultat += (
                f"Probabilité de précipitations : {probabilite} %\n"
            )

        else:
            precipitation = horaires[
                "precipitation"
            ][index_proche]

            resultat += (
                f"Précipitations observées : {precipitation} mm\n"
                "Remarque : il s'agit de données historiques, "
                "pas d'une prévision."
            )

        return resultat

    except requests.exceptions.RequestException as e:
        return f"Erreur lors de la récupération de la météo : {e}"

    except Exception as e:
        return f"Une erreur est survenue : {e}"
