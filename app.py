from flask import Flask, render_template, request, redirect, url_for, jsonify


app = Flask(__name__)

# Simulação de um banco de dados
# Adicione a chave 'foto' com o caminho da imagem de cada veículo
veiculos = {
    'compactos': [
        {'id': 1, 'nome': 'Fiat Mobi', 'opcionais': ['Ar condicionado', 'Vidros elétricos'], 'valor': 80.00, 'foto': 'mobi.jpg'},
        {'id': 2, 'nome': 'Renault Kwid', 'opcionais': ['Ar condicionado'], 'valor': 75.00, 'foto': 'kwid.jpg'},
    ],
    'suvs': [
        {'id': 3, 'nome': 'Jeep Renegade', 'opcionais': ['Ar condicionado', 'Multimídia', 'Direção elétrica'], 'valor': 150.00, 'foto': 'renegade.jpg'},
        {'id': 4, 'nome': 'Nissan Kicks', 'opcionais': ['Ar condicionado', 'Direção elétrica'], 'valor': 140.00, 'foto': 'kicks.jpg'},
    ],
    'esportivos': [
        {'id': 5, 'nome': 'Ford Mustang', 'opcionais': ['Motor V8', 'Câmbio automático', 'Bancos de couro'], 'valor': 350.00, 'foto': 'mustang.jpg'},
    ]
}

# (O resto do seu código Flask permanece o mesmo)
@app.route('/')
def index():
    # ...
    # Se você quiser fotos nas categorias, adicione-as aqui também.
    # Exemplo: categorias = {'compactos': {'foto': 'categoria_compactos.jpg'}, 'suvs': {'foto': 'categoria_suvs.jpg'}}
    # e depois ajuste o template index.html para usar isso.
    # Por enquanto, vamos manter a simplicidade e focar nas fotos dos veículos.
    categorias = veiculos.keys()
    return render_template('index.html', categorias=categorias)


def _find_vehicle_and_category(vehicle_id):
    """Helper: encontra um veículo e sua categoria pelo id."""
    for categoria_nome, lista in veiculos.items():
        for v in lista:
            if v.get('id') == vehicle_id:
                return v, categoria_nome
    return None, None


def recommend_for_selection(vehicle_id=None, top_k=3):
    """MVP rule-based recommender.

    - Se vier `vehicle_id`: recomenda outros veículos da mesma categoria ordenados por proximidade de preço.
    - Se não vier `vehicle_id`: recomenda os veículos mais baratos disponíveis (fallback genérico).
    Retorna lista de dicionários com keys: id, nome, valor, foto, motivo, score.
    """
    candidates = []
    if vehicle_id:
        selected, categoria = _find_vehicle_and_category(vehicle_id)
        if selected and categoria:
            for v in veiculos.get(categoria, []):
                if v.get('id') == vehicle_id:
                    continue
                # score baseado na proximidade do preço (quanto menor a diferença, maior o score)
                price_diff = abs(v.get('valor', 0) - selected.get('valor', 0))
                score = 1 / (1 + price_diff)
                candidates.append((score, v, f"Semelhante ao {selected.get('nome')}: mesma categoria"))
    # Fallback: recomendar veículos mais baratos (globais)
    if not candidates:
        for lista in veiculos.values():
            for v in lista:
                score = 1 / (1 + v.get('valor', 0))
                candidates.append((score, v, "Boa opção por preço/valor"))

    # ordenar por score decrescente e retornar top_k
    candidates.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, v, reason in candidates[:top_k]:
        results.append({
            'id': v.get('id'),
            'nome': v.get('nome'),
            'valor': v.get('valor'),
            'foto': v.get('foto'),
            'motivo': reason,
            'score': round(float(score), 4)
        })
    return results


@app.route('/api/recommendations')
def api_recommendations():
    """Endpoint simples de recomendações.

    Query params: vehicle_id (opcional)
    """
    vehicle_id = request.args.get('vehicle_id', default=None, type=int)
    recs = recommend_for_selection(vehicle_id=vehicle_id, top_k=3)
    return jsonify({'recommendations': recs})

@app.route('/categoria/<categoria_nome>')
def ver_categoria(categoria_nome):
    if categoria_nome in veiculos:
        lista_veiculos = veiculos[categoria_nome]
        return render_template('categoria.html', categoria=categoria_nome, veiculos=lista_veiculos)
    else:
        return "Categoria não encontrada", 404

@app.route('/checkout/<int:veiculo_id>')
def checkout(veiculo_id):
    veiculo_selecionado = None
    for categoria in veiculos.values():
        for veiculo in categoria:
            if veiculo['id'] == veiculo_id:
                veiculo_selecionado = veiculo
                break
        if veiculo_selecionado:
            break

    if veiculo_selecionado:
        return render_template('checkout.html', veiculo=veiculo_selecionado)
    else:
        return "Veículo não encontrado", 404

if __name__ == '__main__':
    app.run(debug=True)