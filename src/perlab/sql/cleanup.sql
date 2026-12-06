\timing on

delete
from
	empresas
where
	cnpj_basico = '08314885'
	and natureza_juridica = '0000';

alter table empresas 
	add primary key (cnpj_basico);

alter table estabelecimentos 
	add primary key (cnpj_basico, cnpj_ordem, cnpj_dv);

alter table estabelecimentos
  alter column data_inicio type date
    using case when pg_input_is_valid(data_inicio, 'date') then data_inicio::date end,
  alter column data_situacao_cadastral type date
    using case when pg_input_is_valid(data_situacao_cadastral, 'date') then data_situacao_cadastral::date end;

alter table empresas
  alter column capital_social type numeric
    using replace(capital_social, ',', '.')::numeric;