from flask import Flask, render_template, request, send_file
from docxtpl import DocxTemplate
from datetime import datetime
import os
import subprocess  # Importante para chamar o LibreOffice no Linux

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DOCUMENTOS_DIR = os.path.join(BASE_DIR, "documentos")
os.makedirs(DOCUMENTOS_DIR, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        tipo = request.form["tipo"]
        
        meses = {
            1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
            5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
            9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
        }

        data_evento = request.form["data"]
        data_obj = datetime.strptime(data_evento, "%Y-%m-%d")
        data_formatada = f"{data_obj.day:02d} de {meses[data_obj.month]} de {data_obj.year}"

        hoje = datetime.now()
        data_atual = f"{hoje.day:02d} de {meses[hoje.month]} de {hoje.year}"

        dados = {
            "nome": request.form["nome"],
            "cargo": request.form["cargo"],
            "congregacao": request.form["congregacao"],
            "evento": request.form["evento"],
            "data": data_formatada,
            "data_atual": data_atual,
            "horario": request.form["horario"],
            "local": request.form["local"],
            "pregador": request.form["pregador"],
            "cidade": request.form["cidade"],
            "igreja": request.form["igreja"],
            "pastor": request.form["pastor"],
            "telefone": request.form["telefone"],
            "culto": "( )", "congresso": "( )", "ebf": "( )", "conferencia": "( )"
        }

        if tipo == "Culto Especial": dados["culto"] = "(X)"
        elif tipo == "Congresso": dados["congresso"] = "(X)"
        elif tipo == "EBF": dados["ebf"] = "(X)"
        elif tipo == "Conferência": dados["conferencia"] = "(X)"

        template_path = os.path.join(BASE_DIR, "modelos", "solicitacao.docx")
        doc = DocxTemplate(template_path)
        doc.render(dados)

        nome_evento = request.form["evento"].strip().replace(" ", "_")
        nome_pregador = request.form["pregador"].strip().replace(" ", "_")
        nome_base = f"Solicitacao_{nome_evento}_{nome_pregador}_{hoje.strftime('%d-%m-%Y')}"

        output_docx = os.path.join(DOCUMENTOS_DIR, nome_base + ".docx")
        output_pdf = os.path.join(DOCUMENTOS_DIR, nome_base + ".pdf")

        # Salva o arquivo Word temporário
        doc.save(output_docx)

        # ==========================================
        # CONVERSÃO VIA LIBREOFFICE (Compatível com Render)
        # ==========================================
        try:
            # Comando universal para o LibreOffice converter docx para pdf salvando na pasta destino
            subprocess.run([
                'libreoffice', '--headless', '--convert-to', 'pdf', 
                '--outdir', DOCUMENTOS_DIR, output_docx
            ], check=True)
        except Exception as e:
            return f"Erro na conversão para PDF: {str(e)}", 500

        return send_file(
            output_pdf,
            as_attachment=True,
            download_name=os.path.basename(output_pdf)
        )

    return render_template("index.html")

# Configuração ideal para produção e Render
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)