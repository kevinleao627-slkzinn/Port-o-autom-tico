import cv2
import mediapipe as mp
import numpy as np
import os
import time
from whatsapp import enviar_resposta_whatsapp

def normalizar(landmarks):
    lm = np.array([[p.x, p.y, p.z] for p in landmarks])
    nariz = lm[1]
    lm -= nariz
    olho_esq = lm[33]
    olho_dir = lm[263]
    dist_olhos = np.linalg.norm(olho_dir - olho_esq)
    if dist_olhos > 0:
        lm /= dist_olhos
    return lm.flatten()

PASTA = "embeddings"
NOME_USUARIO = "Kevin"
LIMIAR = 0.75

# Timer para 3 segundos
tempo_inicio = None
mensagem_enviada = False

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5
)

embeddings = []
for arquivo in os.listdir(PASTA):
    if arquivo.endswith(".npy"):
        emb = np.load(os.path.join(PASTA, arquivo))
        embeddings.append(emb)

if len(embeddings) == 0:
    print("Nenhum embedding encontrado!")
    exit()

print(f"{len(embeddings)} embeddings carregados.")

camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("Não foi possível acessar a câmera!")
    exit()

print("Sistema iniciado. Olhe para a câmera...")
time.sleep(1)

while True:
    ret, frame = camera.read()
    if not ret:
        print("Erro na câmera")
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        face = results.multi_face_landmarks[0]
        emb = normalizar(face.landmark)

        distancias = [np.linalg.norm(emb - e) for e in embeddings]
        menor_dist = min(distancias)

        # ------------------------
        #  AVALIAÇÃO DO RECONHECIMENTO
        # ------------------------
        if menor_dist < LIMIAR:
            texto = f"ACESSO LIBERADO ({NOME_USUARIO})"
            cor = (0, 255, 0)

            # Iniciar ou manter o temporizador
            if tempo_inicio is None:
                tempo_inicio = time.time()

            # Verifica se já passou 3 segundos
            if not mensagem_enviada and (time.time() - tempo_inicio >= 1):
                enviar_resposta_whatsapp("Acesso Liberado")
                print("Mensagem enviada: Acesso Liberado")
                mensagem_enviada = True

        else:
            texto = "ACESSO NEGADO"
            cor = (0, 0, 255)
            # Resetar timer e permissão
            tempo_inicio = None
            mensagem_enviada = False

        # ------------------------
        # DESENHO NA TELA
        # ------------------------
        h, w, _ = frame.shape
        xmin = int(min([p.x for p in face.landmark]) * w)
        ymin = int(min([p.y for p in face.landmark]) * h)
        xmax = int(max([p.x for p in face.landmark]) * w)
        ymax = int(max([p.y for p in face.landmark]) * h)
        cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), cor, 2)

        cv2.putText(frame, texto, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, cor, 3)
        cv2.putText(frame, f"Distância: {menor_dist:.4f}", (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        # Mostrar tempo restante
        if tempo_inicio is not None and not mensagem_enviada:
            restante = 1 - (time.time() - tempo_inicio)
            cv2.putText(frame, f"Validando: {restante:.1f}s", (20, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    else:
        cv2.putText(frame, "Rosto não detectado", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        # Resetar timer se o rosto sumir
        tempo_inicio = None
        mensagem_enviada = False

    cv2.imshow("Reconhecimento Facial - Porta", frame)
    if cv2.waitKey(1) == 27:  # ESC
        break

camera.release()
cv2.destroyAllWindows()
