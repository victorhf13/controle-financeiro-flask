from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///financeiro.db"

db = SQLAlchemy(app)


class Transacao(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    descricao = db.Column(
        db.String(100),
        nullable=False
    )

    valor = db.Column(
        db.Float,
        nullable=False
    )

    tipo = db.Column(
        db.String(10),
        nullable=False
    )  

    data = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )


@app.route("/")
def home():

    transacoes = Transacao.query.order_by(
        Transacao.data.desc()
    ).all()

    total_receitas = sum(
        t.valor
        for t in transacoes
        if t.tipo == "receita"
    )

    total_despesas = sum(
        t.valor
        for t in transacoes
        if t.tipo == "despesa"
    )

    saldo = total_receitas - total_despesas

    return render_template(
        "index.html",
        transacoes=transacoes,
        saldo=saldo,
        total_receitas=total_receitas,
        total_despesas=total_despesas
    )


@app.route("/nova-transacao", methods=["POST"])
def nova_transacao():

    descricao = request.form["descricao"]

    valor = float(request.form["valor"])

    tipo = request.form["tipo"]

    transacao = Transacao(
        descricao=descricao,
        valor=valor,
        tipo=tipo
    )

    db.session.add(transacao)
    db.session.commit()

    return redirect("/")


@app.route("/excluir/<int:id>")
def excluir(id):

    transacao = Transacao.query.get_or_404(id)

    db.session.delete(transacao)
    db.session.commit()

    return redirect("/")


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)