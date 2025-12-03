import cv2
import mediapipe as mp
import numpy as np
import os
import time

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
os.makedirs(PASTA, exist_ok=True)
TOTAL_EMBEDDINGS = 100
NOME_USUARIO = "Kevin"

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5
)

camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("Não foi possível acessar a câmera!")
    exit()

print("Captura de embeddings. Olhe para a câmera.")

contador = 0
while contador < TOTAL_EMBEDDINGS:
    ret, frame = camera.read()
    if not ret:
        print("Erro na câmera")
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        face = results.multi_face_landmarks[0]
        emb = normalizar(face.landmark)
        np.save(os.path.join(PASTA, f"embedding_{contador+1}.npy"), emb)
        contador += 1
        print(f"✔ Embedding {contador}/{TOTAL_EMBEDDINGS} salvo!")

        cv2.putText(frame, f"EMBEDDING {contador}/{TOTAL_EMBEDDINGS}",
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
        time.sleep(0.5) 
    else:
        cv2.putText(frame, "Rosto não detectado", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

    cv2.imshow("Captura de Embeddings", frame)
    if cv2.waitKey(1) == 27: 
        break

camera.release()
cv2.destroyAllWindows()
print(f"Captura concluída. Embeddings salvos em: {PASTA}")
