import pandas as pd
import plotly.express as px
import streamlit as st

from sklearn.datasets import load_breast_cancer, load_iris, load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


DATASETS = {
    "Ирисы": load_iris,
    "Вино": load_wine,
    "Рак молочной железы": load_breast_cancer,
}

MODELS = [
    "Логистическая регрессия",
    "k ближайших соседей",
    "Случайный лес"
]


@st.cache_data
def load_data(name):
    ds = DATASETS[name]()

    X = pd.DataFrame(ds.data, columns=ds.feature_names)
    y = pd.Series(ds.target, name="target")

    return X, y, list(ds.target_names)


def split(X, y, test_size):
    return train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=42,
        stratify=y
    )


def build_model(name, params):
    if name == "Логистическая регрессия":
        clf = LogisticRegression(
            C=params["C"],
            max_iter=1000
        )

    elif name == "k ближайших соседей":
        clf = KNeighborsClassifier(
            n_neighbors=params["k"]
        )

    else:
        clf = RandomForestClassifier(
            n_estimators=params["n"],
            max_depth=params["depth"],
            random_state=42
        )

    return make_pipeline(
        StandardScaler(),
        clf
    )


@st.cache_resource
def train_model(dataset, model_name, params, test_size):
    X, y, _ = load_data(dataset)

    X_train, _, y_train, _ = split(X, y, test_size)

    model = build_model(model_name, params)
    model.fit(X_train, y_train)

    return model


st.title("Классификация: обучение и предсказание")


with st.sidebar:
    st.header("Настройки")

    dataset = st.selectbox(
        "Набор данных",
        list(DATASETS)
    )

    model_name = st.selectbox(
        "Модель",
        MODELS
    )

    test_size = st.slider(
        "Доля тестовой выборки",
        0.1,
        0.5,
        0.25,
        0.05
    )

    params = {}

    if model_name == "Логистическая регрессия":
        params["C"] = st.slider(
            "C (обратная сила регуляризации)",
            0.01,
            10.0,
            1.0
        )

    elif model_name == "k ближайших соседей":
        params["k"] = st.slider(
            "Число соседей k",
            1,
            25,
            5
        )

    else:
        params["n"] = st.slider(
            "Число деревьев",
            10,
            300,
            100,
            10
        )

        params["depth"] = st.slider(
            "Максимальная глубина",
            1,
            20,
            5
        )


X, y, class_names = load_data(dataset)

X_train, X_test, y_train, y_test = split(
    X,
    y,
    test_size
)

model = train_model(
    dataset,
    model_name,
    params,
    test_size
)

y_pred = model.predict(X_test)


tab_data, tab_quality, tab_predict = st.tabs(
    ["Данные", "Качество модели", "Предсказание"]
)


with tab_data:
    c1, c2, c3 = st.columns(3)

    c1.metric("Объектов", len(X))
    c2.metric("Признаков", X.shape[1])
    c3.metric("Классов", len(class_names))

    st.dataframe(
        X.assign(класс=[class_names[i] for i in y]),
        hide_index=True
    )


with tab_quality:
    st.metric(
        "Accuracy на тесте",
        f"{accuracy_score(y_test, y_pred):.3f}"
    )

    cm = confusion_matrix(y_test, y_pred)

    fig = px.imshow(
        cm,
        text_auto=True,
        x=class_names,
        y=class_names,
        labels={
            "x": "Предсказано",
            "y": "Истинный класс",
            "color": "Число"
        },
        title="Матрица ошибок"
    )

    st.plotly_chart(fig)

    rep = classification_report(
        y_test,
        y_pred,
        target_names=class_names,
        output_dict=True
    )

    st.dataframe(
        pd.DataFrame(rep).T.round(3)
    )


with tab_predict:
    st.write(
        "Задайте значения признаков и получите предсказание."
    )

    values = {}

    cols = st.columns(2)

    for i, feature in enumerate(X.columns):
        values[feature] = cols[i % 2].slider(
            feature,
            float(X[feature].min()),
            float(X[feature].max()),
            float(X[feature].mean()),
            key=f"{dataset}_{feature}"
        )

    if st.button("Предсказать"):
        proba = model.predict_proba(
            pd.DataFrame([values])
        )[0]

        st.success(
            f"Предсказанный класс: **{class_names[proba.argmax()]}**"
        )

        st.bar_chart(
            pd.Series(
                proba,
                index=class_names,
                name="Вероятность"
            )
        )