from models import Reagent

class QuickSearch:
    def search_reagents(self, session, query):
        """Быстрый поиск реагентов по названию, CAS номеру или описанию"""
        try:
            if not query or len(query.strip()) == 0:
                return session.query(Reagent).limit(50).all()
                
            search_term = f'%{query.strip()}%'
            return session.query(Reagent).filter(
                Reagent.name.ilike(search_term) |
                Reagent.cas_number.ilike(search_term) |
                Reagent.description.ilike(search_term)
            ).all()
        except Exception as e:
            print(f"Ошибка поиска: {e}")
            return []
    
    def filter_by_toxicity(self, session, toxicity_class_id):
        """Фильтрация по классу токсичности"""
        try:
            return session.query(Reagent).filter_by(
                toxicity_class_id=toxicity_class_id
            ).all()
        except Exception as e:
            print(f"Ошибка фильтрации: {e}")
            return []