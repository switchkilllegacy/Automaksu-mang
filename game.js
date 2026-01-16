// Game state management
const GameState = {
    currentCorrectIndex: 0,
    canGuess: true,
    currentDifficulty: 3,
    gameData: null
};

// Score management with session storage fallback
const ScoreManager = {
    get() {
        try {
            return parseInt(sessionStorage.getItem('gameScore')) || 0;
        } catch {
            return 0;
        }
    },
    
    set(score) {
        try {
            sessionStorage.setItem('gameScore', score);
        } catch (e) {
            console.warn('Unable to save score:', e);
        }
        this.display(score);
    },
    
    update(change) {
        this.set(this.get() + change);
    },
    
    display(score) {
        const el = document.getElementById('score');
        if (el) {
            el.textContent = score;
            // Add animation on score change
            el.classList.remove('score-change');
            void el.offsetWidth; // Trigger reflow
            el.classList.add('score-change');
        }
    },
    
    reset() {
        this.set(0);
    }
};

// Utility functions
const Utils = {
    formatNumber(num) {
        return Number(num).toLocaleString('et-EE', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    },
    
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func(...args), wait);
        };
    },
    
    smoothScroll(element, options = {}) {
        element?.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center',
            ...options 
        });
    }
};

// UI Management
const UI = {
    show(elementId) {
        document.getElementById(elementId)?.classList.remove('hidden');
    },
    
    hide(elementId) {
        document.getElementById(elementId)?.classList.add('hidden');
    },
    
    setContent(elementId, content) {
        const el = document.getElementById(elementId);
        if (el) el.innerHTML = content;
    },
    
    showLoading(containerId) {
        this.setContent(containerId, `
            <div style="text-align: center; padding: 40px; width: 100%; grid-column: 1 / -1;">
                <div class="spinner"></div>
                <div style="margin-top: 20px; color: #666; font-size: 0.9rem;">
                    Laen uut vooru...
                </div>
            </div>
        `);
    },
    
    showError(containerId, message) {
        this.setContent(containerId, `
            <div class="error-message">
                <strong>⚠️ Viga:</strong> ${message}<br>
                <button onclick="loadNewRound()" class="retry-button">Proovi uuesti</button>
            </div>
        `);
    },
    
    removeContinueButton() {
        document.querySelector('.continue-button-container')?.remove();
    }
};

// Card creation
function createCarCard(car, index) {
    const emoji = {
        'Sedaan': '🚗',
        'Universaal': '🚙',
        'Maastur': '🚙',
        'Hatchback': '🚗',
        'Kupee': '🏎️'
    }[car.kere_nimetus] || '🚗';
    
    return `
        <div class="card" onclick="makeGuess(${index})" role="button" tabindex="0" aria-label="Vali ${car.mark} ${car.mudel}">
            <div class="card-body">
                <h5 class="card-title">
                    ${emoji} ${car.mark} ${car.mudel}
                    <span class="feedback-container"></span>
                </h5>
                <p class="card-text">
                    <strong>📅 Registreeritud:</strong> ${car.esmane_reg}<br>
                    <strong>⚡ Võimsus:</strong> ${car.mootori_voimsus} kW<br>
                    <strong>🔧 Mootor:</strong> ${car.mootori_maht} cm³<br>
                    <strong>⛽ Kütus:</strong> ${car.kytuse_tyyp}<br>
                    <strong>⚖️ Täismass:</strong> ${car.taismass} kg<br>
                    <strong>🏷️ Kere:</strong> ${car.kere_nimetus}<br>
                    <strong>🌍 CO₂:</strong> ${car.co2} g/km
                </p>
                <div class="car-taxes hidden">
                    <strong>💰 Aastamaks:</strong> <span class="annual-tax"></span> €<br>
                    <strong>📝 Registreerimistasu:</strong> <span class="registration-fee"></span> €
                </div>
            </div>
        </div>
    `;
}

// Game control functions
function startGame(difficulty) {
    GameState.currentDifficulty = difficulty;
    UI.hide('start-screen');
    UI.show('game-wrapper');
    ScoreManager.reset();
    loadNewRound();
}

function restartGame() {
    ScoreManager.reset();
    loadNewRound();
}

function exitToMenu() {
    ScoreManager.reset();
    UI.hide('game-wrapper');
    UI.show('start-screen');
    UI.removeContinueButton();
}

// Load new game round
async function loadNewRound() {
    GameState.canGuess = true;
    UI.removeContinueButton();
    UI.showLoading('cars-container');
    UI.setContent('target-taxes', '');
    
    try {
        const response = await fetch(`/data.php?count=${GameState.currentDifficulty}`);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        if (!data.target || !data.cars) {
            throw new Error('Vigased andmed serverist');
        }
        
        // Small delay for better UX
        await new Promise(resolve => setTimeout(resolve, 400));
        
        GameState.gameData = data;
        GameState.currentCorrectIndex = data.correctIndex;
        
        // Display target taxes
        UI.setContent('target-taxes', `
            <div class="tax-display">
                <div>Aastamaks: <strong>${Utils.formatNumber(data.target.aastamaks)} €</strong></div>
                <div>Registreerimistasu: <strong>${Utils.formatNumber(data.target.registreerimistasu)} €</strong></div>
            </div>
        `);
        
        // Display cars
        const cardsHTML = data.cars.map((car, index) => createCarCard(car, index)).join('');
        UI.setContent('cars-container', cardsHTML);
        
        // Add keyboard support
        addKeyboardSupport();
        
    } catch (error) {
        console.error('Viga andmete laadimisel:', error);
        UI.showError('cars-container', error.message);
    }
}

// Handle guess
async function makeGuess(index) {
    if (!GameState.canGuess) return;
    GameState.canGuess = false;
    
    const cards = document.querySelectorAll('.card');
    const correctCard = cards[GameState.currentCorrectIndex];
    const selectedCard = cards[index];
    const isCorrect = index === GameState.currentCorrectIndex;
    
    // Mark correct card
    correctCard.classList.add('correct');
    
    // Add feedback
    const feedbackText = document.createElement('span');
    feedbackText.className = `feedback-text ${isCorrect ? 'correct' : 'incorrect'}`;
    feedbackText.textContent = isCorrect ? ' ✓ ÕIGE!' : ' ✗ VALE!';
    selectedCard.querySelector('.feedback-container').appendChild(feedbackText);
    
    // Mark incorrect card if wrong
    if (!isCorrect) {
        selectedCard.classList.add('incorrect');
        // Add shake animation
        selectedCard.classList.add('shake');
        setTimeout(() => selectedCard.classList.remove('shake'), 500);
    }
    
    // Update score with animation
    ScoreManager.update(isCorrect ? 1 : -1);
    
    // Reveal all car taxes
    cards.forEach((card, cardIndex) => {
        const cardTaxes = card.querySelector('.car-taxes');
        const carData = GameState.gameData.cars[cardIndex];
        
        cardTaxes.querySelector('.annual-tax').textContent = Utils.formatNumber(carData.aastamaks);
        cardTaxes.querySelector('.registration-fee').textContent = Utils.formatNumber(carData.registreerimistasu);
        
        // Stagger the reveal animation
        setTimeout(() => {
            cardTaxes.classList.remove('hidden');
            cardTaxes.classList.add('reveal');
        }, cardIndex * 100);
    });
    
    // Add continue button after short delay
    setTimeout(() => {
        const buttonContainer = document.createElement('div');
        buttonContainer.className = 'continue-button-container';
        buttonContainer.innerHTML = `
            <button onclick="loadNewRound()" class="continue-button">
                Jätka järgmise vooruga →
            </button>
        `;
        
        document.getElementById('cars-container').after(buttonContainer);
        Utils.smoothScroll(buttonContainer);
    }, 800);
}

// Keyboard navigation support
function addKeyboardSupport() {
    document.querySelectorAll('.card').forEach((card, index) => {
        card.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                makeGuess(index);
            }
        });
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    ScoreManager.display(ScoreManager.get());
    
    // Add keyboard shortcuts for difficulty selection
    document.addEventListener('keydown', (e) => {
        if (document.getElementById('start-screen').classList.contains('hidden')) return;
        
        if (e.key === '1' || e.key === '2') startGame(2);
        else if (e.key === '3') startGame(3);
        else if (e.key === '4') startGame(4);
    });
});