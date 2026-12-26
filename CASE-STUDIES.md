# Three backend engineering decisions

[Parsa Emami](https://parsaaemm.dev/about/) · [Résumé](https://parsaaemm.dev/resume/) · [LinkedIn](https://www.linkedin.com/in/parsaaemm/)

## Attestara — What does a passing release policy establish?

A release reviewer sees a green status. The file the reviewer downloaded might have changed after the report was generated. A policy decision alone cannot answer that question.

I separated the policy result, file integrity and signer trust in a Go CLI and a browser viewer. In the [viewer](https://parsa-emami.github.io/Attestara/#passport), select **Load example**. The report says **pass**. Both byte integrity and signer trust say **Not checked**. The displayed assessment stays **Unverified**.

The distinction matters when reviewing a release without access to the original files. Follow the [local verification walkthrough](REPRODUCE.md) to run the CLI against synthetic files. The documented successful verification exits 0. Changing a referenced file makes the check exit 2. The viewer alone cannot repeat that check.

[Source](https://github.com/Parsa-Emami/Attestara) · [Release checks](https://github.com/Parsa-Emami/Attestara/actions/runs/50506162198) · [Independent evaluation](https://github.com/Parsa-Emami/Attestara/issues/20)

## Demian — Can a practice run demonstrate backend capacity?

A phone can complete a game even when the service that records competition results is unavailable. I separated the static practice path from the Laravel API so that each can be tested independently.

Open the [practice build](https://parsa-emami.github.io/Demian/), start Dino Run and retry after a loss. The [checked-in preview](https://github.com/Parsa-Emami/Demian/tree/main/playable) can also be served locally without a database. This tests a player journey. It does not exercise ranking, redemption or a live prize system.

For the service, inspect the [isolated 100-client job](https://github.com/Parsa-Emami/Demian/actions/runs/51903371788). It passed for that CI environment. A production estimate would also need the deployed database, real traffic patterns and operational measurements.

[Source](https://github.com/Parsa-Emami/Demian) · [Practice deployment](https://github.com/Parsa-Emami/Demian/actions/runs/51903371659) · [Mobile playtest](https://github.com/Parsa-Emami/Demian/issues/240)

## Backend Failure Atlas — What survives the gap between commit and send?

An order commits and the process exits before sending the event. I reproduced that boundary with a disk-backed SQLite fixture and a synthetic receiver. The fix saves an outbox record in the same transaction as the order. A relay can then discover pending work after a restart.

| BFA-008 observation | Direct send | Transactional outbox |
| --- | ---: | ---: |
| Orders committed | 1 | 1 |
| Recovery passes | 2 | 2 |
| Events delivered | 0 | 1 |
| Pending events at the end | 0 | 0 |

The empty queue looks healthy in both runs. Counting what arrived at the receiver catches the missing event. The result covers this failure schedule. A crash after delivery but before acknowledgement still calls for deduplication.

[Compare the recorded results](https://parsa-emami.github.io/backend-failure-atlas/cases/bfa-008-transactional-outbox/index.html) or follow the [setup](https://github.com/Parsa-Emami/backend-failure-atlas#verify-the-first-failure) and run these commands separately. The broken case exits 10 by design. The fixed case exits 0.

```sh
uv run --locked bfa run BFA-008 broken
uv run --locked bfa run BFA-008 fixed
```

[Source](https://github.com/Parsa-Emami/backend-failure-atlas) · [Verification run](https://github.com/Parsa-Emami/backend-failure-atlas/actions/runs/50768315289) · [Independent first-run protocol for BFA-001](https://github.com/Parsa-Emami/backend-failure-atlas/issues/7)

## Contributions accepted upstream

These nine pull requests were merged in eight external repositories between 12 and 22 December 2026. Each link records the change and its merge. The review applies to the contribution itself.

| Work | Merged change |
| --- | --- |
| Regression testing | [Archify preserved command quoting in a Windows baseline test](https://github.com/tt-a1i/archify/pull/1852) |
| Shell tooling | [Cheatsheet protected its checkout during Bash skill sync](https://github.com/AmirRghp/cheatsheet/pull/1) |
| Framework documentation | Symfony covered the [Messenger time limit](https://github.com/symfony/symfony-docs/pull/23629) and [translation dump formats](https://github.com/symfony/symfony-docs/pull/23634) |
| Dependency management | [Composer documented how to find its global binary directory](https://github.com/composer/composer/pull/13381) |
| API documentation | [API Platform explained internal IRIs for nested DTOs](https://github.com/api-platform/docs/pull/2407) |
| Upgrade guidance | [php-amqplib clarified a connection constructor change](https://github.com/php-amqplib/php-amqplib/pull/1260) |
| Dependency injection | [PHP-DI documented constructor property promotion](https://github.com/PHP-DI/PHP-DI/pull/925) |
| Project listing | [Awesome Honeypots added MirageMesh](https://github.com/paralax/awesome-honeypots/pull/177) |

[Back to profile](README.md)
