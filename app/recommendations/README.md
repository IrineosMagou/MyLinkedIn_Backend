# 📊 Recommendations

The `app/recommendations` directory contains the article recommendation pipeline. It trains a latent-factor model from user interactions, stores the learned matrices as NumPy files, and produces article IDs for the authenticated user's feed.

## 📁 Structure

- `train.py`: builds the interaction matrix, trains the model, evaluates it, and saves the learned matrices.
- `system.py`: loads the matrices, scores articles for one user, filters results, and returns the top recommendations.
- `user_matrix.npy`: persisted user latent-factor matrix.
- `article_matrix.npy`: persisted article latent-factor matrix.
- `populate_database.py`: utility for generating/populating local database data.
- `profile_pics.py`: supporting local data-generation utility.

## 🧮 Matrix Factorization

Matrix factorization represents users and articles as vectors in a smaller latent space. Instead of storing a full user-by-article preference table, the system approximates it as:

$$
R \approx U V^T
$$

where:

- `R` is the observed user-article interaction matrix.
- `U` contains one latent vector for each user.
- `V` contains one latent vector for each article.
- The dot product of a user vector and an article vector estimates the user's interest in that article.

In this project, `train.py` creates `R` from the SQLite `interactions` table. Its values come from recorded article activity such as views, likes, or comments. Missing interactions are represented as zero. The model uses 10 latent factors and updates the user and article vectors for observed interactions using an error signal, learning rate, and regularization.

The training objective is based on reducing the difference between an observed interaction and the predicted score:

$$
\hat{r}_{u,i} = U_u \cdot V_i
$$

The training code also includes an article-category vector and adds a weighted category contribution while updating the factors. This allows category information to influence the learned representation in addition to individual user-article activity.

## 🔄 Recommendation Flow

```mermaid
flowchart TD
    DB[(SQLite interactions)] --> Train[train.py]
    Train --> UserMatrix[user_matrix.npy]
    Train --> ArticleMatrix[article_matrix.npy]
    Request[User feed request] --> System[system.py]
    UserMatrix --> System
    ArticleMatrix --> System
    DB --> System
    System --> Scores[Predicted article scores]
    Scores --> Filter[Remove already-interacted articles]
    DB --> Network[Read connected users' interactions]
    Network --> Filter
    Filter --> Top[Top recommendations]
    Top --> Feed[ArticlesService]
```

When `ArticlesService.get_user_feed_articles` is called:

1. `system.py` loads the persisted user and article matrices.
2. It selects the requesting user's latent vector.
3. It calculates scores with a dot product against every article vector.
4. It removes articles already present in the user's interaction history.
5. It also considers articles interacted with by the user's connections, ranking them with the user's predicted scores.
6. It returns the highest-ranked article IDs.
7. `ArticlesService` fetches those articles and merges them with the regular user/connection feed.

The default runtime request returns up to six recommendation IDs. New users without a learned row receive a zero-initialized row, which is a basic cold-start fallback.

## 💾 Training Artifacts

Training writes `user_matrix.npy` and `article_matrix.npy` for later inference. Retraining should be performed after meaningful interaction data changes. The current training script is a standalone data-processing workflow and is not run automatically when the FastAPI application starts.
