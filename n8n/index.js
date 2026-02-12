
async function loadFood() {
    try {
        // Using a CORS proxy (api.allorigins.win) to bypass the browser restriction
        const response = await fetch('https://api.allorigins.win/raw?url=https://www.w3schools.com/xml/simple.xml')

        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        const xmlText = await response.text()
        const xmldoc = new DOMParser().parseFromString(xmlText, 'text/xml')

        const foods = xmldoc.getElementsByTagName('food')
        const foodArray = []
        for (let food of foods) {
            foodArray.push({
                name: food.getElementsByTagName('name')[0].textContent,
                price: food.getElementsByTagName('price')[0].textContent,
                description: food.getElementsByTagName('description')[0].textContent,
                calories: food.getElementsByTagName('calories')[0].textContent,
            })
        }
        console.log(foodArray);
        renderFood(foodArray)
    } catch (error) {
        console.error('Error fetching XML:', error);
    }
}
loadFood();

function renderFood(items) {
    const container = document.getElementById('food')
    container.innerHTML = ''

    items.forEach(item => {
        container.innerHTML += `
        <div class="hotel-card">
         <h3>${item.name}</h3>
          <p>${item.description}</p>
         <p>Calories: ${item.calories}</p>
          <strong>${item.price}</strong>
        </div>
        `;
    });

}

































// const hotelsArray = []
// fetch('index.xml')
//     .then(res => res.text())
//     .then(xmlText => {
//         const parser = new DOMParser().parseFromString(xmlText, 'text/xml');
//         const hotels = parser.documentElement.getElementsByTagName('hotel');
//         for (let hotel of hotels) {
//             hotelsArray.push({
//                 id: hotel.getElementsByTagName('id')[0].textContent,
//                 name: hotel.getElementsByTagName('name')[0].textContent,
//                 city: hotel.getElementsByTagName('city')[0].textContent,
//                 price: hotel.getElementsByTagName('price')[0].textContent,
//             })
//         }

//         console.log(hotelsArray);

//         hotelsArray.map((hotel, index) => {
//             console.log(index, hotel.id);

//         })
//         renderHotels(hotelsArray);
//     })
//     .catch(err => console.log('Error fetching XML:', err));

// function renderHotels(hotels) {
//     const container = document.getElementById('hotels')
//     container.innerHTML = ''

//     hotels.forEach(hotel => {
//         container.innerHTML += `
//         <div class="hotel-card">
//          <h3>${hotel.name}</h3>
//           <p>${hotel.city}</p>
//          <strong>$${hotel.price}</strong>
//         </div>
//         `;
//     });
// }