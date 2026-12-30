-- Every difference with who is right, and the revenue both sides can agree on.
select
    r.*,
    coalesce(one.correct, rule.correct, case when r.reason = 'match' then 'app' end) as correct,
    coalesce(one.owner, rule.owner) as owner,
    coalesce(one.note, rule.note) as note,
    case coalesce(one.correct, rule.correct, case when r.reason = 'match' then 'app' end)
        when 'app' then r.app_inr
        when 'finance' then r.finance_inr
    end as agreed_inr
from {{ ref('recon_orders') }} as r
left join {{ ref('recon_decisions') }} as one on r.recon_key = one.applies_to
left join {{ ref('recon_decisions') }} as rule on r.reason = rule.applies_to
