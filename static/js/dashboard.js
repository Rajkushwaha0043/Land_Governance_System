(function(){
  fetch('/api/dashboard/statistics/').then(function(r){return r.ok?r.json():Promise.reject();}).then(function(d){
    document.getElementById('d-parcels').textContent = d.total_parcels;
    document.getElementById('d-users').textContent = d.total_users;
    document.getElementById('d-pending').textContent = d.pending_complaints;
    document.getElementById('d-resolved').textContent = d.resolved_complaints;
  }).catch(function(){});

  fetch('/api/dashboard/land-distribution/').then(function(r){return r.json();}).then(function(d){
    new Chart(document.getElementById('chart-landuse'), {
      type:'pie',
      data:{labels:d.labels, datasets:[{data:d.values, backgroundColor:['#2e7d32','#1565c0','#c62828','#757575']}]},
      options:{plugins:{legend:{position:'bottom'}}}
    });
  }).catch(function(){});

  fetch('/api/dashboard/complaint-statistics/').then(function(r){return r.json();}).then(function(d){
    new Chart(document.getElementById('chart-complaints'), {
      type:'bar',
      data:{labels:d.labels, datasets:[{label:'Complaints', data:d.values, backgroundColor:'#1565c0'}]},
      options:{scales:{y:{beginAtZero:true}}}
    });
  }).catch(function(){});
})();
