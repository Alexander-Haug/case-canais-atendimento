# Análise de canais de atendimento: a migração que os dados não recomendam

A liderança de uma operação de atendimento chega com a decisão quase tomada: "o canal de Chat tem a melhor taxa de resolução, vamos migrar volume do Telefone para o Chat no próximo trimestre, confirme com os dados e estime o ganho". O pedido parece razoável, e o número que sustenta ele é verdadeiro: o Chat realmente tem o maior FCR no agregado.

Este projeto mostra por que confirmar esse pedido seria um erro, e o que recomendar no lugar.

FCR é a sigla de First Contact Resolution, a taxa de atendimentos resolvidos logo no primeiro contato, sem o cliente precisar voltar. É o principal indicador de saúde da operação aqui, e é justamente nele que mora a armadilha.

![FCR declarado vs FCR real por canal](docs/fcr_declarado_vs_real.png)

## O problema

A afirmação "o Chat resolve melhor" se apoia em uma média agregada. O trabalho de um analista é desconfiar de média agregada antes de transformar ela em decisão de operação. Duas perguntas guiaram a investigação: o Chat resolve melhor porque é um canal melhor, ou porque recebe os casos mais fáceis? E "resolvido no primeiro contato" significa resolvido de verdade, ou só fechado no sistema?

## A solução

A análise foi construída em cima de duas correções na forma de olhar o dado.

A primeira é estratificar por complexidade do caso, em vez de comparar médias gerais. Quando separo os atendimentos por nível de dificuldade (Baixa, Média, Alta) e comparo canal contra canal dentro de cada nível, o Telefone resolve mais que o Chat nos três. O Chat só lidera no agregado porque três em cada quatro atendimentos dele são de complexidade Baixa, enquanto o Telefone concentra os casos Altos. É um caso de paradoxo de Simpson, quando uma tendência que aparece nos grupos some ou inverte ao juntar tudo numa média só.

A segunda é trocar a régua de resolução. O campo "resolvido no primeiro contato" é preenchido por quem atende. A reabertura em até 7 dias é comportamento observado do cliente. Cruzando os dois, defino o que chamo de FCR real: resolvido no primeiro contato e não reaberto em 7 dias. Por essa régua, o Chat cai da primeira para a última posição, porque tem quase o triplo de reabertura do Telefone entre os casos dados como resolvidos.

## Resultados

Com a evidência tratada, a recomendação contraria o pedido original: não migrar agora. Em vez disso, investigar e corrigir primeiro o vazamento de resolução do Chat, e só depois reavaliar a migração com um piloto controlado.

A simulação da migração (aplicando a performance do Chat por estrato sobre o perfil de casos que hoje vão para o Telefone) aponta queda na resolução real e reabertura praticamente dobrada sobre o volume migrado. Não encontrei nenhum recorte de complexidade em que a migração melhore o resultado.

O Chat não é um canal ruim. Dentro de cada estrato ele é o mais rápido por contato. O problema é que essa velocidade vem junto de uma reabertura alta, e caso que volta consome um segundo atendimento. A recomendação trata o Chat como um canal com potencial real, condicionado a resolver antes o motivo das reaberturas.

## Como o raciocínio está organizado no notebook

O notebook segue a ordem de uma investigação real, não a de um relatório montado de trás para frente:

1. Reconhecimento da base, sem conclusão nenhuma ainda.
2. Bloco A: cinco perguntas sobre a qualidade e a origem dos dados, antes de tocar em qualquer coisa.
3. Bloco A: limpeza decisão a decisão (duplicatas, durações impossíveis, CSAT ausente), cada escolha justificada e com teste de sensibilidade onde a decisão poderia mudar o resultado.
4. Definição das métricas, incluindo o FCR real.
5. Bloco B: a afirmação da liderança se sustenta? E a migração melhora ou piora?
6. Bloco C: a recomendação executiva (o slide está em `recomendacao_executiva.pptx`).
7. Bloco D: estimativa de quantos atendentes seriam necessários para uma praça nova sem histórico, com as premissas explícitas e uma faixa de cenários.
8. Limitações do trabalho, listadas por mim antes que alguém precise apontar.

## Uma nota importante sobre os dados

A base usada neste repositório é **sintética**. O projeto nasceu de um case de processo seletivo, e a base original e o enunciado pertencem à empresa, então não os publico aqui (com a concordância prévia do recrutador).

Para o notebook continuar reproduzível, escrevi o `gerar_dataset_sintetico.py`, que cria um `atendimentos.csv` com a mesma estrutura e os mesmos defeitos propositais da base original (duplicatas, timestamps invertidos, CSAT com ausência não aleatória). As proporções foram calibradas para que os achados centrais (o paradoxo de Simpson e a inversão do ranking pela régua honesta) apareçam de forma realista. Os números exatos que você verá ao rodar diferem um pouco dos comentários do notebook, que descrevem a base original. O raciocínio e as conclusões são idênticos.

## Como rodar

```bash
pip install pandas numpy matplotlib jupyter
python gerar_dataset_sintetico.py        # cria atendimentos.csv
jupyter notebook case_atendimentos.ipynb # abra e rode todas as células
```

## Ferramentas

Python (pandas, numpy, matplotlib), Jupyter Notebook para a análise, e python-pptx para o slide executivo.

## Estrutura do repositório

```
.
├── case_atendimentos.ipynb        # análise completa, Blocos A a D
├── recomendacao_executiva.pptx    # slide de uma página (Bloco C)
├── gerar_dataset_sintetico.py     # gera a base sintética reproduzível
├── docs/
│   └── fcr_declarado_vs_real.png  # gráfico central da análise
└── README.md
```
