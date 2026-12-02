
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import pandas as pd
from sklearn.linear_model import LinearRegression

app = FastAPI(
    title="API CRUD - Regresión Lineal",
    description="API para administrar los datos originales del ejercicio y realizar predicciones.",
    version="1.0.0"
)

# ==========================================
# DATOS ORIGINALES
# ==========================================

datos = pd.DataFrame({
    "id": range(1, 9),
    "Tiempo_horas": [1, 2, 3, 4, 5, 6, 7, 8],
    "Temperatura": [25, 28, 31, 35, 38, 42, 45, 49]
})


# ==========================================
# MODELO PARA CREAR Y ACTUALIZAR
# ==========================================

class DatoEntrada(BaseModel):
    Tiempo_horas: float = Field(gt=0)
    Temperatura: float


# ==========================================
# MODELO PARA RECIBIR LA PREDICCION
# ==========================================

class PrediccionEntrada(BaseModel):
    Tiempo_horas: float = Field(gt=0)


# ==========================================
# GET: CONSULTAR TODOS LOS DATOS
# ==========================================

@app.get("/datos")
def consultar_datos():
    return datos.to_dict(orient="records")


# ==========================================
# GET: CONSULTAR UN DATO POR ID
# ==========================================

@app.get("/datos/{id}")
def consultar_por_id(id: int):

    resultado = datos[datos["id"] == id]

    if resultado.empty:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dato"
        )

    return resultado.to_dict(orient="records")[0]


# ==========================================
# POST: CREAR UN NUEVO DATO
# ==========================================

@app.post("/datos")
def crear_dato(dato: DatoEntrada):

    global datos

    nuevo_id = int(datos["id"].max()) + 1 if not datos.empty else 1

    nuevo_dato = {
        "id": nuevo_id,
        "Tiempo_horas": dato.Tiempo_horas,
        "Temperatura": dato.Temperatura
    }

    datos = pd.concat(
        [datos, pd.DataFrame([nuevo_dato])],
        ignore_index=True
    )

    return {
        "mensaje": "Dato creado correctamente",
        "dato": nuevo_dato
    }


# ==========================================
# PUT: ACTUALIZAR UN DATO POR ID
# ==========================================

@app.put("/datos/{id}")
def actualizar_dato(id: int, dato: DatoEntrada):

    global datos

    if id not in datos["id"].values:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dato para actualizar"
        )

    datos.loc[datos["id"] == id, "Tiempo_horas"] = dato.Tiempo_horas
    datos.loc[datos["id"] == id, "Temperatura"] = dato.Temperatura

    return {
        "mensaje": "Dato actualizado correctamente",
        "dato": datos[datos["id"] == id].to_dict(orient="records")[0]
    }


# ==========================================
# DELETE: ELIMINAR UN DATO POR ID
# ==========================================

@app.delete("/datos/{id}")
def eliminar_dato(id: int):

    global datos

    if id not in datos["id"].values:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el dato para eliminar"
        )

    datos = datos[datos["id"] != id].reset_index(drop=True)

    return {
        "mensaje": "Dato eliminado correctamente",
        "id_eliminado": id
    }


# ==========================================
# POST: PREDECIR TEMPERATURA
# ==========================================

@app.post("/predecir")
def predecir_temperatura(datos_entrada: PrediccionEntrada):

    # Variable independiente
    X = datos[["Tiempo_horas"]]

    # Variable dependiente
    y = datos["Temperatura"]

    # Crear y entrenar el modelo
    modelo = LinearRegression()
    modelo.fit(X, y)

    # Obtener las horas ingresadas
    horas = datos_entrada.Tiempo_horas

    # Realizar la prediccion
    prediccion = modelo.predict(
        pd.DataFrame({
            "Tiempo_horas": [horas]
        })
    )

    # Retornar el resultado
    return {
        "Tiempo_horas": horas,
        "Temperatura_predicha": round(float(prediccion[0]), 2)
    }
