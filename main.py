import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="API de Países que Quiero Conocer",
    description="Catálogo personal de destinos pendientes por visitar con persistencia en JSON.",
    version="1.0.0"
)

ARCHIVO_JSON = "paises.json"

# Funciones para leer y guardar en el archivo JSON
def cargar_paises():
    try:
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def guardar_paises(paises):
    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(paises, f, ensure_ascii=False, indent=4)

# Modelo Pydantic (sin el id, como exige el taller)
class Pais(BaseModel):
    nombre: str
    continente: str
    presupuesto_estimado: int
    visitado: bool

# 1. Listar todos los países
@app.get("/paises")
def listar_paises():
    return cargar_paises()

# 2. Buscar un país por ID (devuelve 404 si no existe)
@app.get("/paises/{pais_id}")
def obtener_pais(pais_id: int):
    paises = cargar_paises()
    for p in paises:
        if p["id"] == pais_id:
            return p
    raise HTTPException(status_code=404, detail="País no encontrado")

# 3. Agregar un nuevo país (calcula el ID automáticamente)
@app.post("/paises", status_code=201)
def agregar_pais(pais: Pais):
    paises = cargar_paises()
    
    # Calcular ID automáticamente
    nuevo_id = 1 if not paises else max(p["id"] for p in paises) + 1
    
    nuevo_pais = {
        "id": nuevo_id,
        "nombre": pais.nombre,
        "continente": pais.continente,
        "presupuesto_estimado": pais.presupuesto_estimado,
        "visitado": pais.visitado
    }
    
    paises.append(nuevo_pais)
    guardar_paises(paises)
    return {"mensaje": "País agregado a tu lista de deseos", "pais": nuevo_pais}

# 4. Editar un país existente (devuelve 404 si no existe)
@app.put("/paises/{pais_id}")
def editar_pais(pais_id: int, pais_actualizado: Pais):
    paises = cargar_paises()
    for i, p in enumerate(paises):
        if p["id"] == pais_id:
            paises[i]["nombre"] = pais_actualizado.nombre
            paises[i]["continente"] = pais_actualizado.continente
            paises[i]["presupuesto_estimado"] = pais_actualizado.presupuesto_estimado
            paises[i]["visitado"] = pais_actualizado.visitado
            
            guardar_paises(paises)
            return {"mensaje": "Datos del país actualizados", "pais": paises[i]}
            
    raise HTTPException(status_code=404, detail="País no encontrado para editar")

# 5. Borrar un país (devuelve 404 si no existe)
@app.delete("/paises/{pais_id}")
def borrar_pais(pais_id: int):
    paises = cargar_paises()
    for i, p in enumerate(paises):
        if p["id"] == pais_id:
            eliminado = paises.pop(i)
            guardar_paises(paises)
            return {"mensaje": "País eliminado de la lista", "pais": eliminado}
            
    raise HTTPException(status_code=404, detail="País no encontrado para borrar")