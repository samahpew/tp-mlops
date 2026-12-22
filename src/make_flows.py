import json, os, sys

dep_id = sys.argv[1]
dossier = os.getcwd().replace('\\', '/')
log = f'{dossier}/reports/alertes.log'
CORPS = ('{"dataframe_records":[{"montant":8500.0,"anciennete":3,'
         '"freq_24h":9,"nuit":1}]}')


def debug(i, z, nom, x, y):
    return {"id": i, "type": "debug", "z": z, "name": nom, "active": True,
            "tosidebar": True, "console": False, "tostatus": True,
            "complete": "payload", "targetType": "msg",
            "statusVal": "payload", "statusType": "auto",
            "x": x, "y": y, "wires": []}


flows = [
    {"id": "tab1", "type": "tab", "label": "Reentrainer d'un clic",
     "disabled": False, "info": ""},
    {"id": "tab2", "type": "tab", "label": "Surveiller le modele",
     "disabled": False, "info": ""},

    # --- Flux 1 : relancer le reentrainement d'un clic ---
    {"id": "i1", "type": "inject", "z": "tab1",
     "name": "Lancer le reentrainement",
     "props": [{"p": "payload", "v": "{}", "vt": "json"}],
     "repeat": "", "crontab": "", "once": False, "onceDelay": 0.1,
     "topic": "", "x": 170, "y": 80, "wires": [["h1"]]},
    {"id": "h1", "type": "http request", "z": "tab1",
     "name": "Prefect : creer une execution", "method": "POST",
     "ret": "obj", "paytoqs": "ignore",
     "url": f"http://127.0.0.1:4200/api/deployments/{dep_id}/create_flow_run",
     "tls": "", "persist": False, "proxy": "", "insecureHTTPParser": False,
     "authType": "", "senderr": False, "headers": [],
     "x": 440, "y": 80, "wires": [["c1"]]},
    {"id": "c1", "type": "change", "z": "tab1", "name": "Resume",
     "rules": [{"t": "set", "p": "payload", "pt": "msg",
                "to": "'Execution ' & payload.name & ' creee, etat : ' & payload.state.name",
                "tot": "jsonata"}],
     "action": "", "property": "", "from": "", "to": "", "reg": False,
     "x": 690, "y": 80, "wires": [["d1"]]},
    debug("d1", "tab1", "Reponse de Prefect", 900, 80),

    # --- Flux 2 : surveiller le modele en service ---
    {"id": "i2", "type": "inject", "z": "tab2", "name": "Toutes les 10 s",
     "props": [{"p": "payload", "v": CORPS, "vt": "json"}],
     "repeat": "10", "crontab": "", "once": False, "onceDelay": 0.1,
     "topic": "", "x": 140, "y": 100, "wires": [["h2"]]},
    {"id": "h2", "type": "http request", "z": "tab2",
     "name": "Modele : /invocations", "method": "POST", "ret": "obj",
     "paytoqs": "ignore", "url": "http://127.0.0.1:8101/invocations",
     "tls": "", "persist": False, "proxy": "", "insecureHTTPParser": False,
     "authType": "", "senderr": False, "headers": [],
     "x": 380, "y": 100, "wires": [["s1"]]},
    {"id": "s1", "type": "switch", "z": "tab2", "name": "Fraude predite ?",
     "property": "payload.predictions[0]", "propertyType": "msg",
     "rules": [{"t": "eq", "v": "1", "vt": "num"},
               {"t": "eq", "v": "0", "vt": "num"}],
     "checkall": "true", "repair": False, "outputs": 2,
     "x": 610, "y": 100, "wires": [["c2"], ["d3"]]},
    {"id": "c2", "type": "change", "z": "tab2", "name": "Message d'alerte",
     "rules": [{"t": "set", "p": "payload", "pt": "msg",
                "to": "Transaction suspecte : 8500 MAD la nuit", "tot": "str"}],
     "action": "", "property": "", "from": "", "to": "", "reg": False,
     "x": 840, "y": 60, "wires": [["d2"]]},
    debug("d2", "tab2", "Alerte fraude", 1060, 60),
    debug("d3", "tab2", "Transaction normale", 850, 140),
    {"id": "k1", "type": "catch", "z": "tab2", "name": "Erreur d'appel",
     "scope": ["h2"], "uncaught": False,
     "x": 140, "y": 260, "wires": [["c3"]]},
    {"id": "c3", "type": "change", "z": "tab2", "name": "Horodater l'incident",
     "rules": [{"t": "set", "p": "payload", "pt": "msg",
                "to": "$now() & ' ALERTE service du modele indisponible : ' & error.message",
                "tot": "jsonata"}],
     "action": "", "property": "", "from": "", "to": "", "reg": False,
     "x": 400, "y": 260, "wires": [["d4", "f1"]]},
    debug("d4", "tab2", "Alerte service", 670, 220),
    {"id": "f1", "type": "file", "z": "tab2", "name": "reports/alertes.log",
     "filename": log, "filenameType": "str", "appendNewline": True,
     "createDir": True, "overwriteFile": "false", "encoding": "none",
     "x": 670, "y": 300, "wires": [[]]},
]

os.makedirs('nodered', exist_ok=True)
json.dump(flows, open('nodered/flows.json', 'w', encoding='utf-8'),
          indent=2, ensure_ascii=False)
print('nodered/flows.json ecrit (deploiement', dep_id + ')')
