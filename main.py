import os
from flask import Flask, request, jsonify
import mysql.connector

app = Flask(__name__)

# O Render vai fornecer estas informações através das 'Environment Variables'
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        port=os.getenv('DB_PORT', 4000) # TiDB usa a porta 4000 por padrão
    )

@app.route('/webhook-thingsboard', methods=['POST'])
def webhook():
    dados = request.json
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        sql = """INSERT INTO telemetria (nivel, gas, servo_pos, latitude, longitude) 
                 VALUES (%s, %s, %s, %s, %s)"""
        
        valores = (
            dados.get('nivel'), 
            dados.get('gas'), 
            dados.get('servo_pos'),
            dados.get('latitude'),
            dados.get('longitude')
        )
        
        cursor.execute(sql, valores)
        conn.commit()
        cursor.close()
        conn.close()
        return "OK", 200
    except Exception as e:
        print(f"Erro: {e}")
        return str(e), 500

if __name__ == "__main__":
    # O Render define a porta automaticamente na variável PORT
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
