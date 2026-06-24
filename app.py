from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random
import datetime
from typing import Optional

app = FastAPI()

# Autoriser les requêtes CORS (pour que le frontend puisse appeler le backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Question(BaseModel):
    text: str
    user_id: Optional[str] = None

REPONSES = {
    "salutations": [
        "Salut ! 👋 Comment puis-je t'aider ?",
        "Bonjour ! Que puis-je faire pour toi aujourd'hui ?",
        "Hey ! Je suis JARVIS, ton assistant personnel. 😊"
    ],
    "blagues": [
        "Pourquoi les plongeurs plongent-ils toujours en arrière ? Parce que sinon ils tombent encore dans le bateau !",
        "Qu'est-ce qui est jaune et qui attend ? Un citron pressé !",
        "Quel est le comble pour un électricien ? De se faire couper le courant !",
    ],
    "date_heure": {
        "date": f"Aujourd'hui, nous sommes le {datetime.date.today().strftime('%d/%m/%Y')}.",
        "heure": f"Il est actuellement {datetime.datetime.now().strftime('%H:%M:%S')}."
    },
    "calcul": {
        "erreur": "Désolé, je n'ai pas compris le calcul. Essaie quelque chose comme '2 + 2'.",
        "succès": "Le résultat de {calcul} est {résultat}."
    },
    "inconnu": [
        "Désolé, je ne comprends pas. Peux-tu reformuler ?",
        "Je ne connais pas la réponse à cette question. Essaie autre chose !",
    ]
}

def effectuer_calcul(expression: str):
    try:
        expression = expression.replace("plus", "+").replace("moins", "-").replace("fois", "*").replace("divisé par", "/")
        résultat = eval(expression)
        return REPONSES["calcul"]["succès"].format(calcul=expression, résultat=résultat)
    except:
        return REPONSES["calcul"]["erreur"]

def classer_question(question: str):
    question = question.lower()
    if any(mot in question for mot in ["bonjour", "salut", "hey", "couco"]):
        return "salutations"
    elif any(mot in question for mot in ["blague", "rigoler", "faire rire"]):
        return "blagues"
    elif any(mot in question for mot in ["date", "aujourd'hui", "jour", "mois", "année"]):
        return "date"
    elif any(mot in question for mot in ["heure", "quelle heure", "temps"]):
        return "heure"
    elif any(mot in question for mot in ["calcul", "+", "-", "*", "/", "plus", "moins", "fois", "divisé"]):
        return "calcul"
    else:
        return "inconnu"

@app.post("/poser_question")
async def poser_question(question: Question):
    texte = question.text
    intention = classer_question(texte)

    if intention == "salutations":
        réponse = random.choice(REPONSES["salutations"])
    elif intention == "blagues":
        réponse = random.choice(REPONSES["blagues"])
    elif intention == "date":
        réponse = REPONSES["date_heure"]["date"]
    elif intention == "heure":
        réponse = REPONSES["date_heure"]["heure"]
    elif intention == "calcul":
        réponse = effectuer_calcul(texte)
    else:
        réponse = random.choice(REPONSES["inconnu"])

    return {"réponse": réponse, "intention": intention}

@app.get("/")
async def racine():
    return {"message": "Bienvenue sur JARVIS ! Utilise /poser_question pour poser une question."}