let currentCorrectIndex = 0;
let canGuess = true;
let currentDifficulty = 3;

function getScore() {
    return parseInt(localStorage.getItem('gameScore')) || 0;
}

function setScore(newScore) {
    localStorage.setItem('gameScore', newScore);
    document.getElementById('score').textContent = newScore;
}

function updateScore(change) {
    const currentScore = getScore();
    setScore(currentScore + change);
}

function formatNumber(num) {
    return Number(num).toLocaleString('et-EE', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

// --- MÄNGU JUHTIMINE ---

function startGame(difficulty) {
    currentDifficulty = difficulty;
    document.getElementById('start-screen').classList.add('hidden');
    document.getElementById('game-wrapper').classList.remove('hidden');
    
    setScore(0);
    loadNewRound();
}

// UUS: See funktsioon on nupu "Alusta nullist" jaoks
// Nullib skoori ja laeb uued autod, aga EI vii menüüsse
function restartGame() {
    setScore(0);
    loadNewRound();
}

// UUS: See funktsioon on nupu "Menüüsse" jaoks
// Nullib skoori ja viib tagasi raskusastme valikusse
function exitToMenu() {
    setScore(0);
    document.getElementById('game-wrapper').classList.add('hidden');
    document.getElementById('start-screen').classList.remove('hidden');
    
    const existingButton = document.querySelector('.continue-button-container');
    if (existingButton) existingButton.remove();
}

// --- HTML GENEREERIMINE ---

function createCarCard(car, index) {
    return `
        <div class="card" onclick="makeGuess(${index})">
            <div class="card-body">
                <h5 class="card-title">
                    🚗 ${car.mark} ${car.mudel}
                    <span class="feedback-container"></span>
                </h5>
                <p class="card-text">
                    <strong>📅 Registreeritud:</strong> ${car.esmane_reg}<br>
                    <strong>⚡ Võimsus:</strong> ${car.mootori_voimsus} kW<br>
                    <strong>🔧 Mootor:</strong> ${car.mootori_maht} cm³<br>
                    <strong>⛽ Kütus:</strong> ${car.kytuse_tyyp}<br>
                    <strong>⚖️ Täismass:</strong> ${car.taismass} kg<br>
                    <strong>🏷️ Kere:</strong> ${car.kere_nimetus}
                </p>
                <div class="car-taxes hidden">
                    <strong>💰 Aastamaks:</strong> <span class="annual-tax"></span> €<br>
                    <strong>📝 Registreerimistasu:</strong> <span class="registration-fee"></span> €
                </div>
            </div>
        </div>
    `;
}

// --- SERVERI PÄRING ---

function loadNewRound() {
    canGuess = true;
    const container = document.getElementById('cars-container');
    const taxesContainer = document.getElementById('target-taxes');
    
    const existingButton = document.querySelector('.continue-button-container');
    if (existingButton) existingButton.remove();
    
    container.innerHTML = `
        <div style="text-align: center; padding: 40px; width: 100%; grid-column: 1 / -1;">
            <div class="spinner"></div>
            <div style="margin-top: 20px; color: #666; font-size: 0.9rem;">Laen uut vooru...</div>
        </div>
    `;
    taxesContainer.innerHTML = '';

    fetch(`/data.php?count=${currentDifficulty}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) throw new Error(data.error);
            
            setTimeout(() => {
                if (!data.target || !data.cars) throw new Error('Vigased andmed serverist');

                window.gameData = data;
                currentCorrectIndex = data.correctIndex;
                
                taxesContainer.innerHTML = `
                    Aastamaks: <strong>${formatNumber(data.target.aastamaks)} €</strong><br>
                    Registreerimistasu: <strong>${formatNumber(data.target.registreerimistasu)} €</strong>
                `;

                container.innerHTML = data.cars.map((car, index) => 
                    createCarCard(car, index)
                ).join('');
            }, 400);
        })
        .catch(error => {
            console.error('Viga:', error);
            container.innerHTML = `<div class="error warning">Viga: ${error.message}</div>`;
        });
}

// --- MÄNGU LOOGIKA ---

async function makeGuess(index) {
    if (!canGuess) return;
    canGuess = false;

    const cards = document.querySelectorAll('.card');
    const correctCard = cards[currentCorrectIndex];
    const selectedCard = cards[index];
    
    correctCard.classList.add('correct');
    
    const feedbackText = document.createElement('span');
    feedbackText.className = 'feedback-text ' + (index === currentCorrectIndex ? 'correct' : 'incorrect');
    feedbackText.textContent = index === currentCorrectIndex ? ' ÕIGE!' : ' VALE!';
    
    selectedCard.querySelector('.feedback-container').appendChild(feedbackText);
    
    if (index !== currentCorrectIndex) {
        selectedCard.classList.add('incorrect');
        updateScore(-1);
    } else {
        updateScore(1);
    }

    cards.forEach((card, cardIndex) => {
        const cardTaxes = card.querySelector('.car-taxes');
        cardTaxes.classList.remove('hidden');
        
        const carData = window.gameData.cars[cardIndex];
        cardTaxes.querySelector('.annual-tax').textContent = formatNumber(carData.aastamaks);
        cardTaxes.querySelector('.registration-fee').textContent = formatNumber(carData.registreerimistasu);
    });
    
    const continueButton = document.createElement('button');
    continueButton.textContent = 'Jätka järgmise vooruga';
    continueButton.className = 'continue-button';
    continueButton.onclick = loadNewRound;
    
    const buttonContainer = document.createElement('div');
    buttonContainer.className = 'continue-button-container';
    buttonContainer.appendChild(continueButton);
    
    document.getElementById('cars-container').after(buttonContainer);
    buttonContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('score').textContent = getScore();
});