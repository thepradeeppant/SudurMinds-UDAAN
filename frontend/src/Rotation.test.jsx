import {test,expect} from 'vitest'
import {canConfigure,specPath} from './services/rotation'
test('configuration follows the active community role',()=>{
  const user={memberships:[{role:'coordinator',status:'active',community:'a'},{role:'coordinator',status:'revoked',community:'b'},{role:'provider',status:'active',community:'c'}]}
  expect(['a','b','c'].map(c=>canConfigure(user,c))).toEqual([true,false,false])
  expect(specPath('a')).toBe('/communities/a/specifications')
})
