from flask import Flask, jsonify, request
import psycopg2
import os

app = Flask(__name__)

def get_db_connection():
    """Cria conexão com o banco de dados"""
    try:
        conn = psycopg2.connect(
            host=os.environ.get('DB_HOST', 'db'),
            database=os.environ.get('DB_NAME', 'teste'),
            user=os.environ.get('DB_USER', 'user'),
            password=os.environ.get('DB_PASSWORD', 'pass')
        )
        return conn
    except Exception as e:
        print(f"Erro ao conectar no banco: {e}")
        return None

def init_db():
    """Cria a tabela se não existir"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pessoas (
                    id SERIAL PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL
                )
            ''')
            conn.commit()
            cursor.close()
            conn.close()
            print("✅ Tabela 'pessoas' criada/verificada com sucesso!")
            return True
        except Exception as e:
            print(f"❌ Erro ao criar tabela: {e}")
            return False
    return False

# Inicializar banco
init_db()

@app.route('/')
def home():
    return jsonify({
        "message": "API Básica funcionando!",
        "endpoints": {
            "GET /pessoas": "Listar todas as pessoas",
            "POST /pessoas": "Adicionar uma pessoa (JSON: {nome, email})"
        }
    })

@app.route('/pessoas', methods=['GET'])
def listar_pessoas():
    """Lista todas as pessoas"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Falha na conexão"}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT id, nome, email FROM pessoas ORDER BY id')
        pessoas = cursor.fetchall()
        
        resultado = []
        for pessoa in pessoas:
            resultado.append({
                "id": pessoa[0],
                "nome": pessoa[1],
                "email": pessoa[2]
            })
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "pessoas": resultado,
            "total": len(resultado)
        })
        
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/pessoas', methods=['POST'])
def adicionar_pessoa():
    """Adiciona uma nova pessoa"""
    # Verificar se recebeu JSON
    if not request.json:
        return jsonify({"erro": "Envie dados em JSON"}), 400
    
    # Pegar dados do JSON
    data = request.json
    nome = data.get('nome')
    email = data.get('email')
    
    # Validar dados obrigatórios
    if not nome or not email:
        return jsonify({"erro": "Nome e email são obrigatórios"}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({"erro": "Falha na conexão"}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO pessoas (nome, email) 
            VALUES (%s, %s) RETURNING id
        ''', (nome, email))
        
        pessoa_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "sucesso": True,
            "mensagem": "Pessoa adicionada com sucesso!",
            "id": pessoa_id,
            "pessoa": {
                "nome": nome,
                "email": email
            }
        }), 201
        
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route('/db-test')
def test_db():
    """Testa conexão com o banco"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute('SELECT version()')
            version = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            return jsonify({
                "status": "success", 
                "mensagem": "Conexão OK!",
                "versao_db": version
            })
        except Exception as e:
            return jsonify({"status": "error", "erro": str(e)})
    else:
        return jsonify({"status": "error", "erro": "Falha na conexão"})

if __name__ == '__main__':
    print("🚀 API Básica iniciada!")
    print("📋 GET /pessoas - Listar pessoas")  
    print("➕ POST /pessoas - Adicionar pessoa")
    app.run(host='0.0.0.0', port=5000, debug=True)