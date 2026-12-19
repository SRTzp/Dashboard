"""Enable the Watch layouts exercised by pre-parity assertions."""
def restore_watch(page, *features):
    page.evaluate("""features => {
        features.forEach(feature => v491Parking.set('watch.' + feature));
        if (typeof activeTab !== 'undefined' && activeTab === 'watch') renderWatchlist();
    }""", features)
