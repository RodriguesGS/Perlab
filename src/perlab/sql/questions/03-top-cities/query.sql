with ranking as (
select
		a.municipio,
		a.uf,
		count (*) as total_estabelecimentos_ativos
from
	estabelecimentos a
where
	a.situacao_cadastral = '02'
group by
	1,
	2
order by
	count (*) desc
limit 10
)
select
	c.descricao,
	b.uf,
	b.total_estabelecimentos_ativos
from
	ranking b
inner join municipios c on
	c.codigo = b.municipio
order by
	b.total_estabelecimentos_ativos desc;
