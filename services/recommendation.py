def recommend_meals(user_ingredients, meals):
    results = []

    for meal in meals:
        match_count = 0
        for ingredient in meal["ingredients"]:
            if ingredient in user_ingredients:
                match_count += 1

        if match_count > 0:
            results.append((meal["name"], match_count))

    return sorted(results, key=lambda x: x[1], reverse=True)