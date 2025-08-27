# Como rodar
docker compose up -d

# rode no cmd para adicionar novas pessoas
# Maria Santos
curl -X POST http://localhost:5000/pessoas -H "Content-Type: application/json" -d "{\"nome\": \"Maria Santos\", \"email\": \"maria@email.com\"}"

# João Silva  
curl -X POST http://localhost:5000/pessoas -H "Content-Type: application/json" -d "{\"nome\": \"João Silva\", \"email\": \"joao@email.com\"}"

# Ana Costa
curl -X POST http://localhost:5000/pessoas -H "Content-Type: application/json" -d "{\"nome\": \"Ana Costa\", \"email\": \"ana@email.com\"}"
