fetch('index.xml')
.then(res => res.text())
.then(xmlText => {
    console.log(xmlText);
})
.catch(err => console.log('Error fetching XML:',err));
