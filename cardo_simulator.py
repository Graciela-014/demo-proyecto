import os
import random
import time
from datetime import datetime
from pymongo import MongoClient  # type: ignore
from bson.objectid import ObjectId  # type: ignore

# --- Configuración de MongoDB ---
MONGO_URI = "mongodb://localhost:27017/" 
DB_NAME = "cardo"
COLLECTIONS = {
    "partidas": "partidas",
    "situaciones": "situaciones",
    "objetos": "objetos",
    "emociones": "emociones",
    "lugares": "lugares"
}

# Definición del banco de cartas inicial (ejemplos para poblar la DB)
# Cada categoría tendrá 10 cartas de 3 puntos, 15 de 2 puntos, 25 de 1 punto.
# Total: 50 cartas por categoría * 4 categorías = 200 cartas.
CARD_TEMPLATES = {
    "situaciones": {
        3: ["Un niño volando una cometa", "Una tormenta en el desierto", "Un concierto bajo la lluvia", "Un encuentro inesperado", "La primera vez en el espacio", "Una boda en un bosque encantado", "Un robo de arte en un museo", "El descubrimiento de una nueva especie", "Un viaje en el tiempo", "Un sueño lúcido"],
        2: ["Preparando una cena gourmet", "Un atasco en la ciudad", "Buscando un tesoro escondido", "Aprendiendo a tocar un instrumento", "Una discusión familiar", "Un día de playa soleado", "Visitando un mercado bullicioso", "Resolviendo un rompecabezas", "Esperando un resultado importante", "Un paseo en bicicleta por el campo", "Organizando una fiesta sorpresa", "Escribiendo una carta de amor", "Cuidando un jardín", "Observando las estrellas", "Un picnic en el parque"],
        1: ["Haciendo la cama", "Lavando los platos", "Esperando el autobús", "Caminando por la calle", "Leyendo un libro", "Viendo la televisión", "Comiendo una manzana", "Bebiendo agua", "Abriendo una puerta", "Mirando por la ventana", "Sentado en una silla", "Cerrando un cajón", "Encendiendo una luz", "Apagando un interruptor", "Respirando profundamente", "Parpadeando", "Estirando los brazos", "Bostezando", "Sonriendo", "Frunciendo el ceño", "Asintiendo", "Negando con la cabeza", "Suspirando", "Tocando una mesa", "Escuchando música"]
    },
    "objetos": {
        3: ["Un observatorio marino", "Un reloj de arena mágico", "Un mapa del tesoro antiguo", "Una espada legendaria", "Un telescopio espacial", "Un libro que habla", "Un cofre lleno de joyas", "Un espejo que muestra el futuro", "Un instrumento musical olvidado", "Una nave espacial de juguete"],
        2: ["Una brújula oxidada", "Un paraguas roto", "Un sombrero de copa", "Un viejo álbum de fotos", "Un globo terráqueo", "Un candelabro polvoriento", "Una pluma de ave gigante", "Un diario secreto", "Un baúl lleno de recuerdos", "Una caja de música", "Un ajedrez de cristal", "Un juego de té de porcelana", "Una cámara antigua", "Un mapa estelar", "Un pergamino enrollado"],
        1: ["Un lápiz", "Una taza", "Una silla", "Una mesa", "Un libro", "Un teléfono", "Unas llaves", "Una moneda", "Un zapato", "Una flor", "Una piedra", "Un trozo de papel", "Una cuchara", "Un tenedor", "Un cuchillo", "Un plato", "Un vaso", "Una botella", "Un bolígrafo", "Unas gafas", "Un reloj de pulsera", "Un calcetín", "Una bufanda", "Un guante", "Un botón"]
    },
    "emociones": {
        3: ["Alivio tras un peligro", "Éxtasis por un logro", "Melancolía profunda", "Terror paralizante", "Serenidad absoluta", "Asombro ante lo desconocido", "Euforia incontrolable", "Nostalgia abrumadora", "Paz interior", "Furia desatada"],
        2: ["Curiosidad insaciable", "Frustración creciente", "Expectativa ansiosa", "Orgullo justificado", "Vergüenza repentina", "Envidia secreta", "Compasión sincera", "Resentimiento latente", "Gratitud profunda", "Desilusión amarga", "Alegría contagiosa", "Tristeza silenciosa", "Miedo irracional", "Sorpresa inesperada", "Confianza renovada"],
        1: ["Calma", "Aburrimiento", "Satisfacción", "Inquietud", "Duda", "Interés", "Apatía", "Fastidio", "Paciencia", "Impaciencia", "Contento", "Molestia", "Desgano", "Entusiasmo", "Desinterés", "Preocupación", "Alerta", "Relajación", "Tensión", "Disgusto", "Agrado", "Desconcierto", "Curiosidad", "Indiferencia", "Felicidad"]
    },
    "lugares": {
        3: ["Un templo escondido en la jungla", "Una ciudad flotante en las nubes", "Un laboratorio secreto bajo tierra", "Un castillo sumergido", "Un bosque encantado", "Un planeta desconocido", "Una dimensión paralela", "Un volcán activo", "Una biblioteca infinita", "Un portal a otro mundo"],
        2: ["Una cabaña en la montaña", "Un faro solitario", "Un mercado nocturno bullicioso", "Una estación de tren abandonada", "Un puente colgante sobre un abismo", "Un callejón misterioso", "Un jardín zen", "Una isla desierta", "Un observatorio astronómico", "Un teatro antiguo", "Una cueva con pinturas rupestres", "Un desierto de sal", "Un pueblo fantasma", "Una cascada oculta", "Un cementerio antiguo"],
        1: ["Una calle concurrida", "Un parque", "Una casa", "Una escuela", "Una oficina", "Una tienda", "Un restaurante", "Un hospital", "Una estación de autobús", "Un aeropuerto", "Una playa", "Una montaña", "Un río", "Un lago", "Un bosque", "Un desierto", "Una cueva", "Un puente", "Un camino", "Una habitación", "Una cocina", "Un baño", "Un jardín", "Un balcón", "Una ventana"]
    }
}

# --- Funciones de Utilidad ---

def clear_console():
    """Limpia la consola."""
    os.system('cls' if os.name == 'nt' else 'clear')

def get_db_connection():
    """Establece y devuelve la conexión a la base de datos MongoDB."""
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        print("Conexión a MongoDB exitosa.")
        return db, client
    except Exception as e:
        print(f"Error al conectar a MongoDB: {e}")
        print("Asegúrate de que tu servidor MongoDB esté corriendo en localhost:27017.")
        exit()

def populate_cards(db):
    """
    Prueba las colecciones de cartas si están vacías.
    Asegura que cada categoría tenga la distribución de puntos correcta.
    """
    for category_name in ["situaciones", "objetos", "emociones", "lugares"]:
        collection = db[category_name]
        if collection.count_documents({}) == 0:
            print(f"Poblando colección '{category_name}'...")
            cards_to_insert = []
            for points, descriptions in CARD_TEMPLATES[category_name].items():
                for desc in descriptions:
                    cards_to_insert.append({"description": desc, "points": points})
            collection.insert_many(cards_to_insert)
            print(f"Colección '{category_name}' poblada con {len(cards_to_insert)} cartas.")
        else:
            print(f"Colección '{category_name}' ya contiene cartas. Saltando población.")

def get_random_cards(db):
    """
    Selecciona 3 cartas aleatorias de diferentes categorías del banco de cartas.
    """
    selected_cards = []
    available_categories = list(COLLECTIONS.keys())
    available_categories.remove("partidas") 

    if len(available_categories) < 3:
        print("Error: No hay suficientes categorías de cartas para seleccionar 3 diferentes.")
        exit()

    # Seleccionar 3 categorías únicas al azar
    chosen_categories = random.sample(available_categories, 3)

    for category in chosen_categories:
        collection = db[category]
        # Obtener una carta aleatoria de la colección
        # Usamos aggregation pipeline para obtener una carta aleatoria de forma eficiente
        pipeline = [{"$sample": {"size": 1}}]
        card = list(collection.aggregate(pipeline))
        if card:
            selected_cards.append({
                "description": card[0]["description"],
                "points": card[0]["points"],
                "category": category # Añadir la categoría a la carta seleccionada
            })
        else:
            print(f"Advertencia: No se encontraron cartas en la colección '{category}'.")
            # En un juego real, esto requeriría un manejo de errores más robusto
            # o asegurarse de que las colecciones siempre estén pobladas.
            return None # Indicar un fallo en la selección de cartas

    return selected_cards

def get_player_choice(player_name, cards_display):
    """
    Pide al jugador que elija una carta y valida la entrada.
    """
    while True:
        try:
            choice = int(input(f"Elige una carta (1-{len(cards_display)}): "))
            if 1 <= choice <= len(cards_display):
                return cards_display[choice - 1]
            else:
                print("Elección inválida. Por favor, ingresa un número entre 1 y 3.")
        except ValueError:
            print("Entrada inválida. Por favor, ingresa un número.")

# --- Lógica del Juego ---

def setup_game(db):
    """
    Configura el juego, obtiene los nombres de los jugadores y el número de rondas.
    Registra la partida inicial en la base de datos.
    """
    clear_console()
    print("Cardo\n")
    print("¡Bienvenido al simulador de partidas de Cardo🃏​​!\n")

    player1_name = input("Ingresa el nombre/alias del Jugador 1: ")
    player2_name = input("Ingresa el nombre/alias del Jugador 2: ")

    while True:
        try:
            num_rounds_input = input("Ingresa el número de rondas (mínimo 3, máximo 10): ")
            num_rounds = int(num_rounds_input)
            if 3 <= num_rounds <= 10:
                break
            else:
                print("Número de rondas inválido. Se iniciará el juego con 5 rondas por defecto.")
                num_rounds = 5
                break
        except ValueError:
            print("Entrada inválida. Se iniciará el juego con 5 rondas por defecto.")
            num_rounds = 5
            break

    # Registrar la partida inicial en la base de datos
    partida_doc = {
        "player1_name": player1_name,
        "player2_name": player2_name,
        "num_rounds": num_rounds,
        "start_time": datetime.now(),
        "end_time": None,
        "rounds": [],
        "player1_total_score": 0,
        "player2_total_score": 0,
        "winner_name": None,
        "winner_total_points": None
    }
    partidas_collection = db[COLLECTIONS["partidas"]]
    result = partidas_collection.insert_one(partida_doc)
    partida_id = result.inserted_id
    print(f"\nPartida registrada en la base de datos con ID: {partida_id}")
    time.sleep(2) # Pequeña pausa para que el usuario vea el ID

    return player1_name, player2_name, num_rounds, partida_id

def play_round(db, round_number, cardoelector_name, cardomante_name):
    """
    Ejecuta una sola ronda del juego.
    """
    clear_console()
    print(f"--- Ronda {round_number} ---")
    print(f"Cardoelector: {cardoelector_name}")
    print(f"Cardomante: {cardomante_name}\n")

    # Obtener 3 cartas aleatorias de diferentes categorías
    cards_for_round = get_random_cards(db)
    if not cards_for_round:
        print("No se pudieron obtener cartas para la ronda. Terminando juego.")
        return None, None, None, None # Indicar un error

    # Turno del Cardoelector
    print(f"Hora de elegir {cardoelector_name}")
    for i, card in enumerate(cards_for_round):
        print(f"{i+1}) {card['description']} ({card['points']} puntos)")
    cardoelector_choice = get_player_choice(cardoelector_name, cards_for_round)
    clear_console()

    # Turno del Cardomante
    print(f"Hora de adivinar {cardomante_name}")
    for i, card in enumerate(cards_for_round):
        print(f"{i+1}) {card['description']} ({card['points']} puntos)")
    cardomante_choice = get_player_choice(cardomante_name, cards_for_round)
    clear_console()

    # Puntuación
    cardoelector_score_this_round = 0
    cardomante_score_this_round = 0
    cardomante_guessed_correctly = False

    if cardomante_choice["description"] == cardoelector_choice["description"]:
        cardomante_guessed_correctly = True
        points_earned = cardomante_choice["points"]
        if points_earned in [2, 3]:
            points_earned -= 1 # Restar 1 punto si es de 2 o 3 puntos
        cardomante_score_this_round = points_earned
        print(f"¡{cardomante_name} adivinó correctamente!")
        print(f"Gana {cardomante_score_this_round} puntos.")
    else:
        cardoelector_score_this_round = cardoelector_choice["points"]
        print(f"{cardomante_name} no adivinó. La carta elegida por {cardoelector_name} fue: {cardoelector_choice['description']}")
        print(f"{cardoelector_name} gana {cardoelector_score_this_round} puntos.")

    time.sleep(3) # Pausa para que los jugadores vean el resultado de la ronda

    round_info = {
        "round_number": round_number,
        "cardoelector": cardoelector_name,
        "cardomante": cardomante_name,
        "cards_presented": cards_for_round,
        "cardoelector_choice": cardoelector_choice,
        "cardomante_choice": cardomante_choice,
        "cardomante_guessed_correctly": cardomante_guessed_correctly,
        "cardoelector_score_this_round": cardoelector_score_this_round,
        "cardomante_score_this_round": cardomante_score_this_round
    }

    return round_info, cardoelector_score_this_round, cardomante_score_this_round, cardomante_guessed_correctly

def main():
    """
    Función principal que orquesta el juego.
    """
    db, client = get_db_connection()
    populate_cards(db) # Asegura que las cartas estén en la DB

    player1_name, player2_name, num_rounds, partida_id = setup_game(db)

    # Inicializar puntajes
    player1_score = 0
    player2_score = 0

    # Determinar quién es Cardoelector y Cardomante en la primera ronda
    # Asumimos que el Jugador 1 es Cardoelector en la primera ronda
    current_cardoelector = player1_name
    current_cardomante = player2_name

    partidas_collection = db[COLLECTIONS["partidas"]]

    for i in range(1, num_rounds + 1):
        clear_console()
        print(f"--- INICIANDO RONDA {i} / {num_rounds} ---")
        time.sleep(1)

        # Jugar la ronda
        round_info, cardoelector_round_score, cardomante_round_score, cardomante_guessed = \
            play_round(db, i, current_cardoelector, current_cardomante)

        if round_info is None: # Error al obtener cartas
            print("Juego terminado debido a un error en la selección de cartas.")
            break

        # Actualizar puntajes de los jugadores
        if current_cardoelector == player1_name:
            player1_score += cardoelector_round_score
            player2_score += cardomante_round_score
        else: # current_cardoelector == player2_name
            player2_score += cardoelector_round_score
            player1_score += cardomante_round_score

        # Actualizar el documento de la partida en la base de datos
        partidas_collection.update_one(
            {"_id": partida_id},
            {"$push": {"rounds": round_info},
             "$set": {
                 "player1_total_score": player1_score,
                 "player2_total_score": player2_score
             }}
        )
        print(f"Puntajes actuales: {player1_name}: {player1_score} | {player2_name}: {player2_score}")
        time.sleep(2)

        # Alternar roles para la siguiente ronda
        if current_cardoelector == player1_name:
            current_cardoelector = player2_name
            current_cardomante = player1_name
        else:
            current_cardoelector = player1_name
            current_cardomante = player2_name

    # --- Fin del Juego ---
    clear_console()
    print("\n--- ¡JUEGO TERMINADO! ---")

    winner_name = None
    winner_total_points = 0
    loser_name = None
    loser_total_points = 0

    if player1_score > player2_score:
        winner_name = player1_name
        winner_total_points = player1_score
        loser_name = player2_name
        loser_total_points = player2_score
    elif player2_score > player1_score:
        winner_name = player2_name
        winner_total_points = player2_score
        loser_name = player1_name
        loser_total_points = player1_score
    else:
        winner_name = "Empate"
        winner_total_points = player1_score # O player2_score, es el mismo
        print("¡Es un empate!")

    # Obtener las cartas adivinadas y no adivinadas para el ganador
    # Esto requiere iterar sobre las rondas del documento de la partida
    final_partida_doc = partidas_collection.find_one({"_id": partida_id})
    if final_partida_doc:
        winner_adivined_cards = []
        winner_not_adivined_cards = []

        for r in final_partida_doc["rounds"]:
            if winner_name != "Empate":
                # Si el ganador fue el cardomante de esa ronda y adivinó
                if r["cardomante"] == winner_name and r["cardomante_guessed_correctly"]:
                    winner_adivined_cards.append(f"{r['cardomante_choice']['description']} ({r['cardomante_score_this_round']} pts)")
                # Si el ganador fue el cardoelector de esa ronda y el cardomante no adivinó
                elif r["cardoelector"] == winner_name and not r["cardomante_guessed_correctly"]:
                    winner_not_adivined_cards.append(f"{r['cardoelector_choice']['description']} ({r['cardoelector_score_this_round']} pts)")
            # Para el caso de empate, la lógica de "ganador" es diferente,
            # podríamos mostrar las cartas adivinadas/no adivinadas para ambos jugadores.
            # Por simplicidad, si es empate, no se llenan estas listas para un "ganador" específico.

        # Actualizar el documento final de la partida
        partidas_collection.update_one(
            {"_id": partida_id},
            {"$set": {
                "end_time": datetime.now(),
                "winner_name": winner_name,
                "winner_total_points": winner_total_points,
                "player1_total_score": player1_score, # Asegurar que los totales finales estén actualizados
                "player2_total_score": player2_score
            }}
        )

        if winner_name != "Empate":
            print(f"\n¡Gana {winner_name}!")
            print(f"Puntos como 'cardomante': {', '.join(winner_adivined_cards) if winner_adivined_cards else 'Ninguna'}")
            print(f"Puntos como 'cardoelector': {', '.join(winner_not_adivined_cards) if winner_not_adivined_cards else 'Ninguna'}")
            print(f"Total de puntos: {winner_total_points}")
        else:
            print(f"\n¡Es un empate entre {player1_name} y {player2_name}!")
            print(f"{player1_name} - Total de puntos: {player1_score}")
            print(f"{player2_name} - Total de puntos: {player2_score}")

    else:
        print("No se pudo recuperar el documento final de la partida.")

    client.close()
    print("\nConexión a MongoDB cerrada.")
    print("Gracias por jugar a Cardo. ¡Hasta la próxima!")

if __name__ == "__main__":
    main()
