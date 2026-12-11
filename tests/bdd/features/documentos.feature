Feature: Gestão de Documentos do Notebook
  Como estudante autenticado
  Quero gerenciar os documentos de estudo dentro de um notebook
  Para que o tutor responda com base nos meus materiais

  Scenario: Exibir estado vazio quando o notebook não possui documentos
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui 0 documentos
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    Then o painel de documentos deve exibir a mensagem de vazio

  Scenario: Listar documentos existentes com seus estados
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui os seguintes documentos:
      | id                         | nome          | tipo | tamanhoBytes | status    |
      | 01JD5ZK3Q8X7M2N4P6R8T0DOC1 | processos.pdf | pdf  | 2048         | PRONTO    |
      | 01JD5ZK3Q8X7M2N4P6R8T0DOC2 | memoria.md    | md   | 1024         | INDEXANDO |
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    Then devo visualizar o documento "processos.pdf" na lista de documentos
    And devo visualizar o documento "memoria.md" na lista de documentos

  Scenario: Enviar um documento válido para o notebook
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui 0 documentos
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And envio o arquivo "resumo.txt" com conteúdo "Escalonamento Round-Robin"
    Then devo visualizar o documento "resumo.txt" na lista de documentos

  Scenario: Recusar envio de arquivo com formato não suportado
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui 0 documentos
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And envio o arquivo "programa.exe" com conteúdo "binario"
    Then devo visualizar aviso de documento contendo "tipo não aceito"

  Scenario: Excluir um documento após confirmação em dois cliques
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    And o notebook "01JD5ZK3Q8X7M2N4P6R8T0V2WA" possui os seguintes documentos:
      | id                         | nome          | tipo | tamanhoBytes | status |
      | 01JD5ZK3Q8X7M2N4P6R8T0DOC1 | processos.pdf | pdf  | 2048         | PRONTO |
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And excluo o documento "processos.pdf" confirmando em dois cliques
    Then o documento "processos.pdf" não deve aparecer na lista de documentos
