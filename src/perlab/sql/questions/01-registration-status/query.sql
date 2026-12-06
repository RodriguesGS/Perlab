select
	case
		a.situacao_cadastral 
		when '01' then 'Nula'
		when '02' then 'Ativa'
		when '03' then 'Suspensa'
		when '04' then 'Inapta'
		when '08' then 'Baixada'
		else 'Inválido'
	end as situacao_cadastral,
	count(*) as quantidade,
	round(count(*) * 100.0 / sum(count(*)) over(), 2) as percentual
from
	estabelecimentos a
group by
	a.situacao_cadastral
order by
	count(*) desc;