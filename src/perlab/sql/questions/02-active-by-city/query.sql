select
  b.razao_social,
  a.nome_fantasia,
  concat_ws(', ', a.tipo_logradouro, a.logradouro, a.numero, a.complemento) as endereco,
  a.bairro,
  a.cep
from
  estabelecimentos a
join empresas b on
  b.cnpj_basico = a.cnpj_basico
join municipios c on
  c.codigo = a.municipio
where
  a.situacao_cadastral = '02'
  and c.descricao = 'MARINGA' -- Medida com duas cidades: CURITIBA (grande) e MARINGA (média)
order by
  b.razao_social;