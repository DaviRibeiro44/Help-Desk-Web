import sqlite3
from flask import Flask, render_template, request
from database import criar_tabelas, conectar

app = Flask(__name__, template_folder="TEMPLATES")

criar_tabelas()


@app.route("/")
def inicio():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM chamados")
    total = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM chamados WHERE status = ?",
        ("Aberto",)
    )
    abertos = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM chamados WHERE status = ?",
        ("Em atendimento",)
    )
    em_atendimento = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM chamados WHERE status = ?",
        ("Concluído",)
    )
    concluidos = cursor.fetchone()[0]

    conexao.close()

    return render_template(
        "index.html",
        total=total,
        abertos=abertos,
        em_atendimento=em_atendimento,
        concluidos=concluidos
    )

@app.route("/abrir-chamado", methods=["GET", "POST"])
def abrir_chamado():
    if request.method == "POST":
        solicitante = request.form.get("solicitante")
        titulo = request.form.get("titulo")
        categoria = request.form.get("categoria")
        prioridade = request.form.get("prioridade")
        descricao = request.form.get("descricao")

        if not all([solicitante, titulo, categoria,
                    prioridade, descricao]):
            return "Preencha todos os campos obrigatórios.", 400

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO chamados
            (solicitante, titulo, categoria, prioridade, descricao)
            VALUES (?, ?, ?, ?, ?)
        """, (
            solicitante,
            titulo,
            categoria,
            prioridade,
            descricao
        ))

        conexao.commit()
        numero_chamado = cursor.lastrowid
        conexao.close()

        return f"Chamado #{numero_chamado} cadastrado com sucesso!"

    return render_template("abrir_chamado.html")

@app.route("/consultar-chamados")
def consultar_chamados():
    conexao = conectar()
    conexao.row_factory = sqlite3.Row

    cursor = conexao.cursor()
    cursor.execute(
        "SELECT * FROM chamados ORDER BY id DESC"
    )

    chamados = cursor.fetchall()
    conexao.close()

    return render_template(
        "consultar_chamados.html",
        chamados=chamados
    )

from flask import redirect, url_for

@app.route("/atualizar-status/<int:id>", methods=["POST"])
def atualizar_status(id):
    novo_status = request.form.get("status")

    status_permitidos = [
        "Aberto",
        "Em atendimento",
        "Concluído"
    ]

    if novo_status not in status_permitidos:
        return "Status inválido.", 400

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "UPDATE chamados SET status = ? WHERE id = ?",
        (novo_status, id)
    )

    conexao.commit()
    conexao.close()

    return redirect(url_for("consultar_chamados"))

@app.route("/editar-chamado/<int:id>", methods=["GET", "POST"])
def editar_chamado(id):
    conexao = conectar()
    conexao.row_factory = sqlite3.Row
    cursor = conexao.cursor()

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        categoria = request.form.get("categoria", "").strip()
        prioridade = request.form.get("prioridade", "").strip()
        descricao = request.form.get("descricao", "").strip()

        if not all([titulo, categoria, prioridade, descricao]):
            conexao.close()
            return "Preencha todos os campos.", 400

        if categoria not in ["Hardware", "Software", "Rede", "Outros"]:
            conexao.close()
            return "Categoria inválida.", 400

        if prioridade not in ["Baixa", "Media", "Alta"]:
            conexao.close()
            return "Prioridade inválida.", 400

        cursor.execute("""
            UPDATE chamados
            SET titulo = ?, categoria = ?,
                prioridade = ?, descricao = ?
            WHERE id = ?
        """, (titulo, categoria, prioridade, descricao, id))

        conexao.commit()
        conexao.close()

        return redirect(url_for("consultar_chamados"))

    cursor.execute(
        "SELECT * FROM chamados WHERE id = ?", (id,)
    )
    chamado = cursor.fetchone()
    conexao.close()

    if chamado is None:
        return "Chamado não encontrado.", 404

    return render_template(
        "editar_chamado.html",
        chamado=chamado
    )

if __name__ == "__main__":
    app.run(debug=True)

