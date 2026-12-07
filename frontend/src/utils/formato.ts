export function fechaPeru(valor:string):string {
  if(valor.includes('T')) {
    const fecha=new Date(valor)
    if(!Number.isNaN(fecha.getTime()))return new Intl.DateTimeFormat('es-PE',{timeZone:'America/Lima',day:'2-digit',month:'2-digit',year:'numeric'}).format(fecha)
  }
  const fecha=valor.slice(0,10)
  const partes=fecha.split('-')
  return partes.length===3 ? `${partes[2]}/${partes[1]}/${partes[0]}` : valor
}
