import {useLayoutEffect, useId, useRef, useState} from 'react'
import {useAccount} from '../services/auth'
import {districts} from '../services/districts'

const clean = text => (text || '').normalize('NFC').toLowerCase().replace(/[\s.,·-]+/gu, '')

function matches(places, query) {
  const term = clean(query)
  const words = query.trim().split(/\s+/).map(clean).filter(Boolean)
  const ranked = []
  for (const place of places) {
    const names = [place.name_en,place.name_ne,...(place.aliases || [])].map(clean)
    const fields = [...names,place.district,districts[place.district],place.municipality,
      place.community_en,place.community_ne].map(clean)
    let rank = 5
    if (term) {
      if (names.includes(term)) rank = 0
      else if (names.some(name => name.startsWith(term))) rank = 1
      else if (names.some(name => name.includes(term))) rank = 2
      else if (fields.some(name => name.includes(term))) rank = 3
      else if (!words.every(word => fields.some(field => field.includes(word)))) continue
    }
    ranked.push({place,rank})
  }
  ranked.sort((a,b) => a.rank-b.rank || Number(!!b.place.featured)-Number(!!a.place.featured))
  return (term ? ranked : ranked.slice(0,6)).map(r => r.place)
}

export default function PlaceSearch({name,label,places,value,choose}) {
  const {language,t} = useAccount()
  const id = useId()
  const input = useRef(null)
  const previous = useRef(null)
  const [query,setQuery] = useState('')
  const [open,setOpen] = useState(false)
  const [active,setActive] = useState(-1)
  const selected = places.find(p => p.public_id === value)
  const title = p => p['name_'+language] || p.name_en
  const area = p => t(p.district,districts[p.district] || p.district)
  const options = open ? matches(places,selected?'':query) : []
  const error = t('Choose a place from the suggestions.','सुझावबाट ठाउँ छान्नुहोस्।')

  useLayoutEffect(() => {
    input.current.setCustomValidity(selected || !query ? '' : error)
  }, [selected, query, error])

  function close() {
    setOpen(false)
    setActive(-1)
  }
  function select(place) {
    input.current.setCustomValidity('')
    setQuery('')
    choose(place.public_id)
    previous.current = place
    close()
  }
  function keys(event) {
    if (event.nativeEvent.isComposing) return
    if (event.key === 'Escape') {
      if (!selected && previous.current) select(previous.current)
      else close()
      event.preventDefault()
      return
    }
    if (event.key === 'Enter' && open && (!selected || active>=0)) {
      event.preventDefault()
      const result = options[active] || (!selected && options[0])
      if (result) select(result)
      else close()
      return
    }
    if (!['ArrowDown','ArrowUp'].includes(event.key)) return
    event.preventDefault()
    setOpen(true)
    const size = open ? options.length : matches(places,selected?'':query).length
    if (!size) return
    const next = event.key==='ArrowDown' ? (active+1)%size : (active<=0 ? size-1 : active-1)
    setActive(next)
    requestAnimationFrame(() => document.getElementById(id+'-'+next)?.scrollIntoView({block:'nearest'}))
  }

  return <div className="place-search">
    <label htmlFor={id}>{label}</label>
    <input id={id} ref={input} data-field={name} role="combobox" autoComplete="off" required
      placeholder={t('Search a place or district','ठाउँ वा जिल्ला खोज्नुहोस्')}
      aria-autocomplete="list" aria-expanded={open} aria-controls={id+'-list'}
      aria-activedescendant={open && options[active] ? id+'-'+active : undefined}
      value={selected ? title(selected)+' · '+area(selected) : query}
      onFocus={event => {
        previous.current=selected
        event.target.select()
        setOpen(true)
      }}
      onClick={event => { if (selected) event.target.select(); setOpen(true) }}
      onBlur={close} onKeyDown={keys}
      onChange={event => {
        setQuery(event.target.value)
        if (selected) choose('')
        setActive(-1)
        setOpen(true)
        document.getElementById(id+'-list').scrollTop=0
      }}
    />
    <div className="suggestions" hidden={!open}>
      <ul role="listbox" id={id+'-list'} aria-label={label}>
        {options.map((p,i) => <li id={id+'-'+i} role="option" aria-selected={i===active}
          key={p.public_id} onMouseDown={e=>e.preventDefault()} onClick={()=>select(p)}>
          <strong>{title(p)}</strong>
          <small>{area(p)}{p['community_'+language] && ' · '+p['community_'+language].split(' · ').at(-1)}</small>
        </li>)}
      </ul>
      {open && !options.length && <p role="status">{t('No matches. Try another spelling.','मिलेन। अर्को नाम खोज्नुहोस्।')}</p>}
    </div>
  </div>
}
