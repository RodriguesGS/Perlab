\timing on

delete
from
	empresas
where
	cnpj_basico = '08314885'
	and natureza_juridica = '0000';

alter table empresas add primary key (cnpj_basico);

alter table estabelecimentos add primary key (cnpj_basico, cnpj_ordem, cnpj_dv) ;