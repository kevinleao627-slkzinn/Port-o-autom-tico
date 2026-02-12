# Portão-automatico
🔐 Sistema de Reconhecimento Facial com MediaPipe + Embeddings + WhatsApp Alert

Este projeto implementa um sistema completo de reconhecimento facial local, utilizando:

MediaPipe Face Mesh para detecção de pontos faciais;

Normalização de landmarks para gerar embeddings;

Comparação dos embeddings para identificar usuários autorizados;

Envio automático de mensagem pelo WhatsApp quando o acesso é liberado;

Modo de captura + modo de reconhecimento.

📌 Funcionalidades
✔ Captura de Embeddings

O script capturar_embeddings.py:

Detecta o rosto usando MediaPipe FaceMesh

Extrai 478 landmarks

Aplica a função normalizar()

Gera um embedding (vetor) para cada frame

Salva os embeddings em embeddings/NOME/

✔ Reconhecimento Facial

O script reconhecer.py:

Carrega todos os embeddings das pastas de usuários

Compara cada novo embedding com os já salvos (distância Euclidiana)

Se a menor distância for menor que o limiar, o usuário é reconhecido

Se o rosto permanecer estável por 1 segundo → envia mensagem no WhatsApp

Exibe retângulo, nome, distância e status no vídeo

