/**
 * CamerStream - JavaScript Principal
 * Fonctionnalités interactives de la plateforme
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log('🎬 CamerStream loaded');
    
    // Initialisation des tooltips Bootstrap
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});

/**
 * Acheter un contenu
 * @param {string} contentType - 'film' ou 'musique'
 * @param {number} contentId - ID du contenu
 * @param {number} prix - Prix en FCFA
 */
function acheter(contentType, contentId, prix) {
    if (!confirm(`Confirmer l'achat pour ${prix.toLocaleString()} FCFA ?`)) {
        return;
    }
    
    fetch('/api/purchase', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            content_type: contentType,
            content_id: contentId
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAlert('success', data.message);
            setTimeout(() => location.reload(), 1500);
        } else {
            showAlert('danger', 'Erreur: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Erreur:', error);
        showAlert('danger', 'Une erreur est survenue');
    });
}

/**
 * Ajouter/Retirer des favoris
 * @param {string} contentType - 'film' ou 'musique'
 * @param {number} contentId - ID du contenu
 */
function toggleFavori(contentType, contentId) {
    fetch('/api/favorite', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            content_type: contentType,
            content_id: contentId
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const message = data.action === 'added' ? 'Ajouté aux favoris !' : 'Retiré des favoris';
            showAlert('success', message);
            setTimeout(() => location.reload(), 1000);
        }
    })
    .catch(error => {
        console.error('Erreur:', error);
    });
}

/**
 * Noter un contenu
 * @param {string} contentType - 'film' ou 'musique'
 * @param {number} contentId - ID du contenu
 * @param {number} rating - Note de 1 à 5
 */
function noter(contentType, contentId, rating) {
    fetch('/api/rate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            content_type: contentType,
            content_id: contentId,
            rating: rating
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAlert('success', `Noté ${rating}/5 ⭐`);
            setTimeout(() => location.reload(), 1000);
        }
    })
    .catch(error => {
        console.error('Erreur:', error);
    });
}

/**
 * Afficher une alerte Bootstrap
 * @param {string} type - Type d'alerte (success, danger, warning, info)
 * @param {string} message - Message à afficher
 */
function showAlert(type, message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 80px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alertDiv);
    
    // Auto-dismiss après 3 secondes
    setTimeout(() => {
        alertDiv.remove();
    }, 3000);
}

/**
 * Recherche en temps réel
 * @param {string} query - Terme de recherche
 */
function searchContent(query) {
    if (query.length < 2) return;
    
    fetch(`/api/search?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            // Afficher les résultats
            displaySearchResults(data);
        })
        .catch(error => {
            console.error('Erreur recherche:', error);
        });
}

/**
 * Formater un prix en FCFA
 * @param {number} prix - Prix à formater
 * @returns {string} Prix formaté
 */
function formatPrix(prix) {
    return new Intl.NumberFormat('fr-FR').format(prix) + ' FCFA';
}

/**
 * Afficher le détail d'un score de recommandation
 * @param {Object} scores - Scores par algorithme
 */
function showScoreDetail(scores) {
    const modal = new bootstrap.Modal(document.getElementById('scoreModal'));
    
    document.getElementById('aprioriScore').style.width = `${scores.apriori * 100}%`;
    document.getElementById('contentScore').style.width = `${scores.content_based * 100}%`;
    document.getElementById('clusteringScore').style.width = `${scores.clustering * 100}%`;
    
    modal.show();
}
